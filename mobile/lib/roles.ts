import type { Href } from 'expo-router';

import { canOperate } from './format';
import type { Role } from './types';

export const ROLES: Role[] = ['ADMIN', 'SAFETY_OFFICER', 'VIEWER'];

export const ROLE_LABEL: Record<Role, string> = {
  ADMIN: 'Admin',
  SAFETY_OFFICER: 'Safety Officer',
  VIEWER: 'Viewer',
};

export function isAdmin(role: string | null | undefined): boolean {
  return role === 'ADMIN';
}

/**
 * Who may do what in the administration area. These mirror the backend's
 * permission classes, so the app never offers an action the API would refuse:
 *
 * - alert rules (/api/v1/alert-config/) are ReadOnlyOrAdmin: Admin only;
 * - hot-work permits (/api/v1/hot-work-permits/) are ReadOnlyOrSafetyOfficer,
 *   and revoking needs IsSafetyOfficer, which an Admin also meets;
 * - shift schedules are site configuration: Admin only.
 *
 * Viewers monitor only and see none of it.
 */
export type AdminRoute = 'index' | 'alert-rules' | 'permits' | 'shifts';

const ADMIN_ROUTE_ACCESS: Record<AdminRoute, (role: string | null | undefined) => boolean> = {
  index: canOperate,
  'alert-rules': isAdmin,
  permits: canOperate,
  shifts: isAdmin,
};

export function canIssuePermits(role: string | null | undefined): boolean {
  return ADMIN_ROUTE_ACCESS.permits(role);
}

/** The worker activity summary is a supervisor view (Safety Officer and Admin). */
export function canViewActivity(role: string | null | undefined): boolean {
  return canOperate(role);
}

/** Whether ``role`` may open the admin screen ``route`` (unknown routes are refused). */
export function adminRouteAllowed(role: string | null | undefined, route: string): boolean {
  const check = ADMIN_ROUTE_ACCESS[route as AdminRoute];
  return check ? check(role) : false;
}

export interface AdminSection {
  route: Exclude<AdminRoute, 'index'>;
  href: Href;
  title: string;
  detail: string;
}

const SECTIONS: AdminSection[] = [
  {
    route: 'alert-rules',
    href: '/admin/alert-rules',
    title: 'Alert rules',
    detail: 'Turn alert types on or off, set the inactivity timeout, and choose who is notified by push and e-mail.',
  },
  {
    route: 'permits',
    href: '/admin/permits',
    title: 'Hot-work permits',
    detail: 'Issue and revoke permits for zones where welding or cutting is scheduled.',
  },
  {
    route: 'shifts',
    href: '/admin/shifts',
    title: 'Shift schedules',
    detail: 'Set the site shift times.',
  },
];

/** The administration entries ``role`` may open, in menu order. */
export function adminSections(role: string | null | undefined): AdminSection[] {
  return SECTIONS.filter((s) => adminRouteAllowed(role, s.route));
}

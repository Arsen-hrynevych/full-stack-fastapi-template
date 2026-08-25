import type { Permission } from "@/client"

export function hasPermission(
  permissions: readonly string[] | null | undefined,
  permission: Permission,
): boolean {
  return Boolean(permissions?.includes(permission))
}

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"

const USER_ROLES = ["admin", "manager", "member"] as const

interface RoleSelectProps {
  value: string
  onValueChange: (value: string) => void
}

export function RoleSelect({ value, onValueChange }: RoleSelectProps) {
  return (
    <Select value={value} onValueChange={onValueChange}>
      <SelectTrigger className="w-full" aria-label="Role">
        <SelectValue placeholder="Select a role" />
      </SelectTrigger>
      <SelectContent>
        {USER_ROLES.map((role) => (
          <SelectItem key={role} value={role}>
            {role}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}

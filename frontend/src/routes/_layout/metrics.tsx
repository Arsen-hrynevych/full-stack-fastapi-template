import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { Suspense } from "react"

import { MetricsService, UsersService } from "@/client"
import { hasPermission } from "@/lib/authorization"

export const Route = createFileRoute("/_layout/metrics")({
  component: Metrics,
  beforeLoad: async () => {
    const { data: user } = await UsersService.readUserMe()
    if (!hasPermission(user.permissions, "metrics_read")) {
      throw redirect({
        to: "/forbidden",
      })
    }
  },
  head: () => ({
    meta: [
      {
        title: "Metrics - FastAPI Template",
      },
    ],
  }),
})

function MetricsContent() {
  const { data: metrics } = useSuspenseQuery({
    queryKey: ["metrics"],
    queryFn: async () => (await MetricsService.readMetrics()).data,
  })

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Metrics</h1>
        <p className="text-muted-foreground">
          High-level counts of users and items in the system
        </p>
      </div>
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="rounded-lg border p-6">
          <p className="text-sm text-muted-foreground">Users</p>
          <p className="text-3xl font-bold">{metrics.user_count}</p>
        </div>
        <div className="rounded-lg border p-6">
          <p className="text-sm text-muted-foreground">Items</p>
          <p className="text-3xl font-bold">{metrics.item_count}</p>
        </div>
      </div>
    </div>
  )
}

function Metrics() {
  return (
    <Suspense fallback={<p className="text-muted-foreground">Loading metrics...</p>}>
      <MetricsContent />
    </Suspense>
  )
}

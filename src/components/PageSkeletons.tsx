import { Skeleton } from "@heroui/react";

export function ServiceCardSkeletons({ count = 6 }: { count?: number }) {
  return (
    <>
      {Array.from({ length: count }).map((_, index) => (
        <div
          key={index}
          className="overflow-hidden rounded-md border border-border bg-card shadow-sm"
          aria-hidden="true"
        >
          <Skeleton className="aspect-[16/10] w-full rounded-none" />
          <div className="space-y-4 p-6">
            <Skeleton className="h-7 w-3/4 rounded-sm" />
            <div className="space-y-2">
              <Skeleton className="h-4 w-full rounded-sm" />
              <Skeleton className="h-4 w-11/12 rounded-sm" />
              <Skeleton className="h-4 w-2/3 rounded-sm" />
            </div>
            <div className="space-y-3 pt-1">
              <Skeleton className="h-4 w-10/12 rounded-sm" />
              <Skeleton className="h-4 w-9/12 rounded-sm" />
              <Skeleton className="h-4 w-11/12 rounded-sm" />
            </div>
            <Skeleton className="h-10 w-36 rounded-sm" />
          </div>
        </div>
      ))}
    </>
  );
}

export function ServiceShowcaseSkeleton() {
  return (
    <div className="min-h-screen bg-white" aria-hidden="true">
      <section className="relative min-h-[78svh] overflow-hidden bg-neutral-950">
        <Skeleton className="absolute inset-0 h-full w-full rounded-none opacity-55" />
        <div className="absolute inset-0 bg-gradient-to-r from-black/82 via-black/42 to-black/16" />
        <div className="relative z-10 mx-auto flex min-h-[78svh] w-full max-w-7xl flex-col justify-end px-4 pb-16 pt-32 text-white sm:px-6 lg:px-8">
          <Skeleton className="h-4 w-32 rounded-sm bg-white/20" />
          <Skeleton className="mt-5 h-14 w-full max-w-3xl rounded-sm bg-white/20 sm:h-20" />
          <div className="mt-6 max-w-2xl space-y-3">
            <Skeleton className="h-4 w-full rounded-sm bg-white/20" />
            <Skeleton className="h-4 w-10/12 rounded-sm bg-white/20" />
          </div>
          <Skeleton className="mt-8 h-11 w-40 rounded-sm bg-white/20" />
        </div>
      </section>
      <section className="px-4 py-16 sm:px-6 lg:px-8">
        <div className="mx-auto grid w-full max-w-7xl gap-8 lg:grid-cols-[0.8fr_1.2fr]">
          <div className="space-y-4">
            <Skeleton className="h-4 w-28 rounded-sm" />
            <Skeleton className="h-10 w-3/4 rounded-sm" />
            <div className="space-y-3 pt-3">
              <Skeleton className="h-4 w-full rounded-sm" />
              <Skeleton className="h-4 w-11/12 rounded-sm" />
              <Skeleton className="h-4 w-9/12 rounded-sm" />
            </div>
          </div>
          <div className="grid gap-4 md:grid-cols-2">
            {Array.from({ length: 4 }).map((_, index) => (
              <Skeleton key={index} className="aspect-[4/3] rounded-md" />
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}

export function EmployeeVerificationSkeleton() {
  return (
    <div className="space-y-5" aria-hidden="true">
      <div className="flex items-start gap-4">
        <Skeleton className="h-12 w-12 shrink-0 rounded-full" />
        <div className="min-w-0 flex-1 space-y-3">
          <Skeleton className="h-7 w-8/12 rounded-sm" />
          <Skeleton className="h-4 w-full rounded-sm" />
          <Skeleton className="h-4 w-10/12 rounded-sm" />
        </div>
      </div>
      <div className="grid gap-3 sm:grid-cols-2">
        <Skeleton className="h-24 rounded-sm" />
        <Skeleton className="h-24 rounded-sm" />
      </div>
    </div>
  );
}

import { useQuery } from "@tanstack/react-query";
import { serviceItems } from "@/lib/site-content";
import { fetchPublicList, publicAssetUrl } from "@/lib/public-api";

export type OrgChartGroup = "board" | "leadership" | "dept" | "staff";

export interface EmployeeRecord {
  id: string;
  name: string;
  position: string;
  department: string;
  orgGroup: OrgChartGroup;
  employeeId: string;
  reportsTo: string;
  photoUrl: string;
  isPublished: boolean;
  deletedAt?: string;
}

export interface ServiceImageRecord {
  id: string;
  imageUrl: string;
  altText: string;
  caption: string;
  sortOrder: number;
}

export interface ServicePageRecord {
  id: string;
  slug: string;
  title: string;
  summary: string;
  heroImageUrl: string;
  images: ServiceImageRecord[];
  updatedAt: string;
}

export interface SocialReelRecord {
  id: string;
  title: string;
  href: string;
  sortOrder: number;
  isPublished: boolean;
}

export interface GalleryImageRecord {
  id: string;
  title: string;
  location: string;
  imageUrl: string;
  altText: string;
  sortOrder: number;
  isFeatured: boolean;
  isHero: boolean;
  isPublished: boolean;
}

const fallbackServicePages: ServicePageRecord[] = serviceItems.map((service) => ({
  id: service.slug,
  slug: service.slug,
  title: service.title,
  summary: service.summary,
  heroImageUrl: service.image,
  images: service.showcaseImages.map((image, index) => ({
    id: `${service.slug}-${index + 1}`,
    imageUrl: image.src,
    altText: image.alt,
    caption: image.caption,
    sortOrder: index + 1,
  })),
  updatedAt: "",
}));

async function loadServices(signal?: AbortSignal): Promise<ServicePageRecord[]> {
  const [services, serviceImages] = await Promise.all([
    fetchPublicList<{
      slug: string;
      title: string;
      summary: string;
      hero_image_url: string;
    }>("services", signal),
    fetchPublicList<{
      id: string | number;
      service_slug: string;
      image_url: string;
      alt_text: string;
      caption: string;
      sort_order: number;
    }>("service-images", signal),
  ]);
  const imagesByService = new Map<string, ServiceImageRecord[]>();

  serviceImages.forEach((image) => {
    const images = imagesByService.get(image.service_slug) ?? [];
    images.push({
      id: String(image.id),
      imageUrl: publicAssetUrl(image.image_url),
      altText: image.alt_text,
      caption: image.caption,
      sortOrder: image.sort_order,
    });
    imagesByService.set(image.service_slug, images);
  });

  return services.map((service) => ({
    id: service.slug,
    slug: service.slug,
    title: service.title,
    summary: service.summary,
    heroImageUrl: publicAssetUrl(service.hero_image_url),
    images: (imagesByService.get(service.slug) ?? []).sort(
      (first, second) => first.sortOrder - second.sortOrder,
    ),
    updatedAt: "",
  }));
}

export function useServicePagesState() {
  const query = useQuery({
    queryKey: ["public", "services"],
    queryFn: ({ signal }) => loadServices(signal),
  });

  return {
    services: query.data ?? fallbackServicePages,
    isLoading: query.isLoading,
    error: query.error,
    retry: () => {
      void query.refetch();
    },
  };
}

async function loadSocialReels(signal?: AbortSignal): Promise<SocialReelRecord[]> {
  const reels = await fetchPublicList<{
    id: string | number;
    title: string;
    href: string;
    sort_order: number;
  }>("social-reels", signal);

  return reels
    .map((reel) => ({
      id: String(reel.id),
      title: reel.title,
      href: reel.href,
      sortOrder: reel.sort_order,
      isPublished: true,
    }))
    .sort((first, second) => first.sortOrder - second.sortOrder || first.title.localeCompare(second.title));
}

export function useSocialReelsState() {
  const query = useQuery({
    queryKey: ["public", "social-reels"],
    queryFn: ({ signal }) => loadSocialReels(signal),
  });

  return {
    reels: query.data ?? [],
    isLoading: query.isLoading,
    error: query.error,
    retry: () => {
      void query.refetch();
    },
  };
}

async function loadGalleryImages(signal?: AbortSignal): Promise<GalleryImageRecord[]> {
  const images = await fetchPublicList<{
    id: string | number;
    title: string;
    location: string;
    image_url: string;
    alt_text: string;
    sort_order: number;
    is_featured: boolean;
    is_hero: boolean;
  }>("gallery-images", signal);

  return images
    .map((image) => ({
      id: String(image.id),
      title: image.title,
      location: image.location,
      imageUrl: publicAssetUrl(image.image_url),
      altText: image.alt_text,
      sortOrder: image.sort_order,
      isFeatured: image.is_featured,
      isHero: image.is_hero,
      isPublished: true,
    }))
    .sort((first, second) => first.sortOrder - second.sortOrder || first.title.localeCompare(second.title));
}

export function useGalleryImagesState() {
  const query = useQuery({
    queryKey: ["public", "gallery-images"],
    queryFn: ({ signal }) => loadGalleryImages(signal),
  });

  return {
    images: query.data ?? [],
    isLoading: query.isLoading,
    error: query.error,
    retry: () => {
      void query.refetch();
    },
  };
}

async function loadPublicEmployees(signal?: AbortSignal): Promise<EmployeeRecord[]> {
  const employees = await fetchPublicList<{
    employee_id: string;
    name: string;
    position: string;
    department: string;
    org_group: string;
    reports_to_employee_id: string | null;
    photo_url: string | null;
    status: string;
  }>("employees", signal);
  const validGroups = new Set<OrgChartGroup>(["board", "leadership", "dept", "staff"]);

  return employees
    .filter((employee) => employee.status.toLowerCase() === "active")
    .map((employee) => ({
      id: employee.employee_id,
      name: employee.name,
      position: employee.position,
      department: employee.department,
      orgGroup: validGroups.has(employee.org_group as OrgChartGroup)
        ? (employee.org_group as OrgChartGroup)
        : "staff",
      employeeId: employee.employee_id,
      reportsTo: employee.reports_to_employee_id ?? "",
      photoUrl: publicAssetUrl(employee.photo_url ?? ""),
      isPublished: true,
    }));
}

export function usePublicEmployeesState() {
  const query = useQuery({
    queryKey: ["public", "employees"],
    queryFn: ({ signal }) => loadPublicEmployees(signal),
  });

  return {
    employees: query.data ?? [],
    isLoading: query.isLoading,
    error: query.error,
    retry: () => {
      void query.refetch();
    },
  };
}

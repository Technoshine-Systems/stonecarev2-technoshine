export interface GoogleMapsReview {
  authorAttribution?: {
    displayName?: string;
    uri?: string;
  };
  rating?: number;
  relativePublishTimeDescription?: string;
  text?: string;
}

interface GoogleMapsPlace {
  displayName?: string;
  formattedAddress?: string;
  id?: string;
  fetchFields(options: { fields: string[] }): Promise<void>;
  googleMapsURI?: string;
  rating?: number;
  reviews?: GoogleMapsReview[];
  userRatingCount?: number;
}

interface GoogleMapsPlacesLibrary {
  Place: new (options: { id: string }) => GoogleMapsPlace;
  searchByText(options: {
    fields: string[];
    maxResultCount: number;
    region: string;
    textQuery: string;
  }): Promise<{ places?: GoogleMapsPlace[] }>;
}

interface GoogleMapsNamespace {
  importLibrary(libraryName: "places"): Promise<GoogleMapsPlacesLibrary>;
}

declare global {
  interface Window {
    google?: {
      maps: GoogleMapsNamespace;
    };
    __technoshineGoogleMapsInit?: () => void;
  }
}

let placesLibraryPromise: Promise<GoogleMapsPlacesLibrary> | undefined;

function loadPlacesLibrary(apiKey: string) {
  const existingMaps = window.google?.maps;
  if (existingMaps) return existingMaps.importLibrary("places");
  if (placesLibraryPromise) return placesLibraryPromise;

  placesLibraryPromise = new Promise<GoogleMapsPlacesLibrary>((resolve, reject) => {
    window.__technoshineGoogleMapsInit = () => {
      delete window.__technoshineGoogleMapsInit;
      const maps = window.google?.maps;
      if (!maps) {
        reject(new Error("Google Maps failed to initialize."));
        return;
      }

      void maps.importLibrary("places").then(resolve, reject);
    };

    const scriptUrl = new URL("https://maps.googleapis.com/maps/api/js");
    scriptUrl.searchParams.set("key", apiKey);
    scriptUrl.searchParams.set("v", "weekly");
    scriptUrl.searchParams.set("loading", "async");
    scriptUrl.searchParams.set("callback", "__technoshineGoogleMapsInit");

    const script = document.createElement("script");
    script.src = scriptUrl.toString();
    script.async = true;
    script.onerror = () => {
      delete window.__technoshineGoogleMapsInit;
      reject(new Error("Unable to load Google Maps."));
    };
    document.head.appendChild(script);
  }).catch((error: unknown) => {
    placesLibraryPromise = undefined;
    throw error;
  });

  return placesLibraryPromise;
}

export async function fetchGoogleMapsReviews(
  apiKey: string,
  options: { placeId?: string; placeQuery?: string },
) {
  const normalizedApiKey = apiKey.trim();
  const normalizedPlaceId = options.placeId?.trim() ?? "";
  const normalizedPlaceQuery = options.placeQuery?.trim() ?? "";
  if (!normalizedApiKey || (!normalizedPlaceId && !normalizedPlaceQuery)) {
    throw new Error("A Google Maps API key and place name or Place ID are required.");
  }

  const placesLibrary = await loadPlacesLibrary(normalizedApiKey);
  const { Place } = placesLibrary;
  let placeId = normalizedPlaceId;

  if (!placeId) {
    const { places } = await placesLibrary.searchByText({
      textQuery: normalizedPlaceQuery,
      fields: ["id", "displayName", "formattedAddress"],
      region: "ph",
      maxResultCount: 5,
    });
    const normalizedQuery = normalizedPlaceQuery.split(",")[0].trim().toLowerCase();
    const match = places?.find(
      (candidate) =>
        candidate.displayName?.toLowerCase().includes(normalizedQuery) &&
        /cubao|quezon city/i.test(candidate.formattedAddress ?? ""),
    ) ?? places?.find((candidate) => candidate.displayName?.toLowerCase().includes(normalizedQuery));

    if (!match?.id) {
      throw new Error(`No Google Maps place matching "${normalizedPlaceQuery}" was found.`);
    }

    placeId = match.id;
  }

  const place = new Place({ id: placeId });
  await place.fetchFields({
    fields: ["googleMapsURI", "rating", "reviews", "userRatingCount"],
  });

  return {
    reviews: place.reviews ?? [],
    rating: place.rating,
    reviewCount: place.userRatingCount,
    googleMapsUrl: place.googleMapsURI,
  };
}

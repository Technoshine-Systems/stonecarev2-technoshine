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
  fetchFields(options: { fields: string[] }): Promise<void>;
  googleMapsURI?: string;
  rating?: number;
  reviews?: GoogleMapsReview[];
  userRatingCount?: number;
}

interface GoogleMapsPlacesLibrary {
  Place: new (options: { id: string }) => GoogleMapsPlace;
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

export async function fetchGoogleMapsReviews(apiKey: string, placeId: string) {
  const normalizedApiKey = apiKey.trim();
  const normalizedPlaceId = placeId.trim();
  if (!normalizedApiKey || !normalizedPlaceId) {
    throw new Error("Google Maps API key and Place ID are required.");
  }

  const { Place } = await loadPlacesLibrary(normalizedApiKey);
  const place = new Place({ id: normalizedPlaceId });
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

import { useEffect, useState } from "react";
import { publicAssetUrl } from "@/lib/public-api";

interface ServiceImageProps {
  src: string;
  fallbackSrc?: string;
  alt: string;
  loading?: "eager" | "lazy";
  decoding?: "async";
  className: string;
}

export function ServiceImage({
  src,
  fallbackSrc,
  ...imageProps
}: ServiceImageProps) {
  const [currentSrc, setCurrentSrc] = useState(src);

  useEffect(() => {
    setCurrentSrc(src);
  }, [src, fallbackSrc]);

  const currentUrl = publicAssetUrl(currentSrc);
  const fallbackUrl = fallbackSrc ? publicAssetUrl(fallbackSrc) : "";

  return (
    <img
      {...imageProps}
      src={currentUrl}
      onError={() => {
        if (fallbackSrc && fallbackUrl && currentUrl !== fallbackUrl) {
          setCurrentSrc(fallbackSrc);
        }
      }}
    />
  );
}

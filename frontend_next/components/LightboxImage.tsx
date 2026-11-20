'use client';

import { useState } from 'react';
import Image from 'next/image';
import { buildBlurUrl } from '@/lib/cloudinary';

type Props = {
  src: string;
  alt: string;
  onClick?: (e: React.MouseEvent) => void;
};

/**
 * Image lightbox plein écran avec blur-up.
 *   - Image HD servie par next/image : le loader Cloudinary génère le srcset
 *     responsive (jusqu'à ~1920px pour sizes="95vw") + AVIF/WebP auto
 *   - Blur background pendant le chargement (URL Cloudinary floutée, passée en
 *     `unoptimized` pour que le loader ne remplace pas la transformation e_blur)
 *   - object-contain pour préserver l'aspect ratio
 */
export function LightboxImage({ src, alt, onClick }: Props) {
  // On mémorise la source chargée plutôt qu'un booléen : au changement de
  // `src`, `loaded` repasse à false sans avoir besoin d'un effet de reset.
  const [loadedSrc, setLoadedSrc] = useState<string | null>(null);
  const loaded = loadedSrc === src;
  const isCloudinary = src.includes('res.cloudinary.com');
  const blurUrl = isCloudinary ? buildBlurUrl(src) : null;

  return (
    <div className="relative w-[95vw] h-[90vh]" onClick={onClick}>
      {blurUrl && !loaded && (
        <Image
          src={blurUrl}
          alt=""
          aria-hidden
          fill
          unoptimized
          className="object-contain blur-2xl scale-110"
        />
      )}
      <Image
        src={src}
        alt={alt}
        fill
        sizes="95vw"
        quality={85}
        onLoad={() => setLoadedSrc(src)}
        className={`object-contain transition-opacity duration-300 ${loaded ? 'opacity-100' : 'opacity-0'}`}
      />
    </div>
  );
}

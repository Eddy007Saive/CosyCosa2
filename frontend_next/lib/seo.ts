// Shared SEO/GEO constants — production site URL + verified business info.
// Facts come from the site copy (footer, legal pages, contact page) and from the
// authoritative Google Business Profile (postal address, Google listing link);
// nothing about the company is invented.

export const SITE_URL = 'https://cosycasa.fr';

export const BUSINESS_INFO = {
  name: 'Cosy Casa Conciergerie',
  legalName: 'Cosy Casa (SARL AT OME)',
  url: SITE_URL,
  telephone: '+33615876470',
  email: 'hello@conciergerie-cosycasa.fr',
  logo: `${SITE_URL}/cosycasa-logo.png`,
  image: `${SITE_URL}/og-image.png`,
  // Postal address = Google Business Profile (authoritative). The locality is
  // San Gavino di Carbini (20137), NOT Porto-Vecchio — Porto-Vecchio is the area
  // served (see areaServed / marketing copy), not the registered address.
  address: {
    '@type': 'PostalAddress',
    streetAddress: '357 Strada di Puretta',
    addressLocality: 'San Gavino di Carbini',
    addressRegion: 'Corse-du-Sud',
    postalCode: '20137',
    addressCountry: 'FR',
  },
  areaServed: [
    'Porto-Vecchio',
    'Lecci',
    'Pinarello',
    'Sainte-Lucie de Porto-Vecchio',
    'Zonza',
    'Bonifacio',
    'Corse-du-Sud',
  ],
  sameAs: [
    'https://www.facebook.com/profile.php?id=61556104644895',
    'https://www.instagram.com/cosycasaconciergerie/',
    'https://maps.google.com/maps?cid=16043829855627241275',
  ],
} as const;

// Témoignages réellement affichés sur la page d'accueil (i18n `testimonials.items`,
// clients nominatifs). Avis authentiques 5★ — balisés tels qu'affichés, sans
// agrégat inventé au-delà de ce qui est visible sur le site.
export const BUSINESS_REVIEWS = [
  { author: 'Stéphane', text: "Excellent contact, Julie est très professionnelle et soucieuse du détail. A recommander !" },
  { author: 'Lilou', text: "Magnifique, à l'écoute, conseil, prestation à la hauteur." },
  { author: 'Thomas', text: "Une collaboration fiable et efficace. Le fonctionnement est simple et l'accès à notre tableau de bord permet de suivre en temps réel l'activité de notre logement. Un revenu régulier, devenu passif grâce à Cosy Casa." },
  { author: 'Marie Christine', text: "Nous faisions les choses nous-mêmes et la location nous prenait un temps fou. Depuis que nous avons confié notre logement à Cosy Casa, nous sommes libérés et ravis de la prise en main." },
  { author: 'Noemi', text: "Nous avons fait appel à Julie pour la location estivale de notre bien. Très à l'écoute, disponible et fiable. Je recommande !" },
] as const;

/**
 * LocalBusiness JSON-LD. Address + Google listing link come from the Google
 * Business Profile (authoritative). Reviews mirror the named testimonials
 * displayed on the home page (no rating is fabricated beyond those real 5★ avis).
 */
export function getLocalBusinessJsonLd() {
  return {
    '@context': 'https://schema.org',
    '@type': 'LocalBusiness',
    name: BUSINESS_INFO.name,
    legalName: BUSINESS_INFO.legalName,
    url: BUSINESS_INFO.url,
    telephone: BUSINESS_INFO.telephone,
    email: BUSINESS_INFO.email,
    image: BUSINESS_INFO.image,
    logo: BUSINESS_INFO.logo,
    address: BUSINESS_INFO.address,
    areaServed: BUSINESS_INFO.areaServed,
    sameAs: BUSINESS_INFO.sameAs,
    aggregateRating: {
      '@type': 'AggregateRating',
      ratingValue: '5',
      bestRating: '5',
      worstRating: '1',
      reviewCount: BUSINESS_REVIEWS.length,
    },
    review: BUSINESS_REVIEWS.map((r) => ({
      '@type': 'Review',
      author: { '@type': 'Person', name: r.author },
      reviewRating: { '@type': 'Rating', ratingValue: '5', bestRating: '5', worstRating: '1' },
      reviewBody: r.text,
    })),
  };
}

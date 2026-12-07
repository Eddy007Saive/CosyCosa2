'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { useTranslation } from 'react-i18next';
import { ArrowRight, ClipboardCheck, Users, Network, Award, Clock, Settings, Heart } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { getSector, getBlogPost } from '@/lib/api';

const OFFER_ICONS = [ClipboardCheck, Users, Network, Award];
const ADVANTAGE_ICONS = [Clock, Settings, Heart];

function getLangField(obj: Record<string, string>, field: string, lang: string) {
  const map: Record<string, string> = { fr: '_fr', en: '_en', es: '_es', it: '_it' };
  const suffix = map[lang] || '_fr';
  return obj[`${field}${suffix}`] || obj[`${field}_fr`] || '';
}

// Client fallback. The server component (page.tsx) already server-renders blog
// articles with full metadata + JSON-LD; this component handles sector pages and
// also keeps a client-side blog fallback in case the server fetch missed (e.g. a
// transient backend cold-start), so no article ever ends up un-rendered.
export default function SectorPageClient({ slug }: { slug: string }) {
  const { i18n, t } = useTranslation();
  const lang = i18n.language;

  const [sector, setSector] = useState<any>(null);
  const [blogPost, setBlogPost] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Try blog post first, then sector
    getBlogPost(slug)
      .then((data: any) => {
        if (data && data.slug) { setBlogPost(data); setLoading(false); }
        else throw new Error('not a blog');
      })
      .catch(() => {
        getSector(slug)
          .then((data: any) => setSector(data))
          .catch(() => setSector(null))
          .finally(() => setLoading(false));
      });
  }, [slug]);

  // Render blog post from API (client fallback)
  if (blogPost) {
    return (
      <div>
        {blogPost.hero_image && (
          <section
            className="relative min-h-[50vh] flex items-end bg-cover bg-center pt-36"
            style={{ backgroundImage: `url(${blogPost.hero_image})` }}
          >
            <div className="absolute inset-0 bg-gradient-to-t from-black/70 to-black/20" />
            <div className="relative z-10 orso-container pb-12">
              <p className="text-white/60 text-xs uppercase tracking-widest mb-3">{blogPost.author}</p>
              <h1 className="font-serif text-3xl sm:text-4xl lg:text-5xl text-white">{blogPost.title}</h1>
            </div>
          </section>
        )}
        {!blogPost.hero_image && (
          <section className="pt-40 pb-12 bg-[#2e2e2e]">
            <div className="orso-container">
              <p className="text-white/60 text-xs uppercase tracking-widest mb-3">{blogPost.author}</p>
              <h1 className="font-serif text-3xl sm:text-4xl lg:text-5xl text-white">{blogPost.title}</h1>
            </div>
          </section>
        )}

        <article className="orso-section bg-white">
          <div className="orso-container max-w-3xl mx-auto">
            {blogPost.excerpt && (
              <p className="text-xl font-light text-gray-600 mb-10 pb-10 border-b border-gray-100 leading-relaxed">
                {blogPost.excerpt}
              </p>
            )}
            <div
              className="prose prose-lg max-w-none font-light text-gray-700 leading-relaxed [&_h2]:font-serif [&_h2]:text-2xl [&_h2]:md:text-3xl [&_h2]:text-[#2e2e2e] [&_h2]:mt-10 [&_h2]:mb-5 [&_h3]:font-serif [&_h3]:text-xl [&_h3]:text-[#2e2e2e] [&_h3]:mt-8 [&_h3]:mb-4 [&_p]:mb-5 [&_ul]:space-y-2 [&_li]:ml-4"
              dangerouslySetInnerHTML={{ __html: blogPost.content || '' }}
            />
            <div className="mt-16 pt-12 border-t border-gray-200 text-center">
              <h3 className="font-serif text-2xl text-[#2e2e2e] mb-6">{t('conciergerie.cta')}</h3>
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Link href="/contact-conciergerie-cosy-casa">
                  <Button className="orso-btn-primary">
                    {t('nav.contact')}
                    <ArrowRight className="ml-2 h-4 w-4" strokeWidth={1.5} />
                  </Button>
                </Link>
                <Link href="/conciergerie">
                  <Button className="orso-btn-secondary">{t('nav.conciergerie')}</Button>
                </Link>
              </div>
            </div>
          </div>
        </article>
      </div>
    );
  }

  // Loading
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center pt-40">
        <p className="text-gray-400 font-light">{t('common.loading')}</p>
      </div>
    );
  }

  // Not found
  if (!sector) {
    return (
      <div className="min-h-screen flex items-center justify-center pt-40">
        <div className="text-center">
          <p className="text-gray-500 mb-4">Page non trouvée</p>
          <Link href="/">
            <Button className="orso-btn-secondary">{t('common.back')}</Button>
          </Link>
        </div>
      </div>
    );
  }

  // Sector page
  const cityName = getLangField(sector, 'city', lang) || slug;
  const offers = sector.offers || [];
  const advantages = sector.advantages || [];

  return (
    <div>
      {/* Hero */}
      <section
        className="relative min-h-[65vh] flex items-center justify-center bg-cover bg-center pt-36"
        style={{
          backgroundImage: sector.hero_image ? `url(${sector.hero_image})` : undefined,
          backgroundColor: '#2e2e2e',
        }}
      >
        {sector.hero_image && <div className="absolute inset-0 bg-black/50" />}
        <div className="relative z-10 orso-container text-center text-white max-w-4xl mx-auto px-6">
          <h1 className="font-serif text-3xl sm:text-4xl lg:text-6xl mb-8">
            Conciergerie à {cityName}
          </h1>
          {getLangField(sector, 'intro', lang) && (
            <p className="text-base md:text-lg font-light leading-relaxed text-white/85 mb-4">
              {getLangField(sector, 'intro', lang)}
            </p>
          )}
          {getLangField(sector, 'intro2', lang) && (
            <p className="text-base md:text-lg font-light leading-relaxed text-white/75">
              {getLangField(sector, 'intro2', lang)}
            </p>
          )}
        </div>
      </section>

      {/* Offers */}
      {offers.length > 0 && (
        <section className="orso-section bg-[#f5f5f3]">
          <div className="orso-container">
            <h2 className="orso-h2 text-center mb-16">
              {lang === 'fr' ? `Nos offres Cosy Casa conciergerie à ${cityName}` :
               lang === 'en' ? `Our Cosy Casa concierge offers in ${cityName}` :
               lang === 'es' ? `Nuestras ofertas en ${cityName}` :
               `Le nostre offerte a ${cityName}`}
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-5xl mx-auto">
              {offers.map((offer: any, index: number) => {
                const Icon = OFFER_ICONS[index % OFFER_ICONS.length];
                return (
                  <div
                    key={index}
                    className="bg-white p-8 md:p-10 border border-gray-100 opacity-0 animate-fade-in-up"
                    style={{ animationDelay: `${index * 100}ms` }}
                  >
                    <div className="w-12 h-12 bg-[#2e2e2e] text-white flex items-center justify-center mb-6">
                      <Icon className="w-6 h-6" strokeWidth={1.5} />
                    </div>
                    <h3 className="font-serif text-xl md:text-2xl text-[#2e2e2e] mb-4">
                      {getLangField(offer, 'title', lang)}
                    </h3>
                    <p className="text-gray-600 font-light leading-relaxed">
                      {getLangField(offer, 'desc', lang)}
                    </p>
                  </div>
                );
              })}
            </div>
          </div>
        </section>
      )}

      {/* Advantages */}
      {advantages.length > 0 && (
        <section className="orso-section bg-white">
          <div className="orso-container">
            <h2 className="orso-h2 text-center mb-16">
              {lang === 'fr' ? `Vos avantages avec la conciergerie Cosy Casa ${cityName}` :
               lang === 'en' ? `Your advantages with Cosy Casa ${cityName}` :
               lang === 'es' ? `Sus ventajas con Cosy Casa ${cityName}` :
               `I vostri vantaggi con Cosy Casa ${cityName}`}
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto">
              {advantages.map((adv: any, index: number) => {
                const Icon = ADVANTAGE_ICONS[index % ADVANTAGE_ICONS.length];
                return (
                  <div
                    key={index}
                    className="text-center opacity-0 animate-fade-in-up"
                    style={{ animationDelay: `${index * 150}ms` }}
                  >
                    <div className="w-16 h-16 border border-[#2e2e2e] flex items-center justify-center mx-auto mb-6">
                      <Icon className="w-7 h-7 text-[#2e2e2e]" strokeWidth={1.2} />
                    </div>
                    <h3 className="font-serif text-xl text-[#2e2e2e] mb-4">
                      {getLangField(adv, 'title', lang)}
                    </h3>
                    <p className="text-gray-600 font-light leading-relaxed">
                      {getLangField(adv, 'desc', lang)}
                    </p>
                  </div>
                );
              })}
            </div>
          </div>
        </section>
      )}

      {/* CTA */}
      <section className="bg-[#2e2e2e] py-20 md:py-28">
        <div className="orso-container text-center">
          <div className="w-12 h-px bg-white/40 mx-auto mb-8" />
          <h2 className="font-serif text-3xl md:text-4xl text-white mb-6">{t('conciergerie.cta')}</h2>
          <Link href="/contact-conciergerie-cosy-casa">
            <Button className="bg-white text-[#2e2e2e] hover:bg-white/90 px-10 py-5 rounded-full uppercase tracking-widest text-xs font-medium">
              {t('nav.contact')}
              <ArrowRight className="ml-2 h-4 w-4" strokeWidth={1.5} />
            </Button>
          </Link>
        </div>
      </section>
    </div>
  );
}

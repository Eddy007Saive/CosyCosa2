import Link from 'next/link';
import { ArrowRight } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { JsonLd } from '@/components/JsonLd';
import { SITE_URL } from '@/lib/seo';

export interface BlogPost {
  slug: string;
  title: string;
  excerpt?: string;
  content?: string;
  hero_image?: string;
  author?: string;
  meta_title?: string;
  meta_description?: string;
  created_at?: string;
  updated_at?: string;
}

const DATE_FMT = new Intl.DateTimeFormat('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' });

function stripHtml(s: string): string {
  return s
    .replace(/<[^>]+>/g, ' ')
    .replace(/&amp;/g, '&')
    .replace(/&#39;|&rsquo;|&apos;/g, "'")
    .replace(/&quot;|&ldquo;|&rdquo;/g, '"')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&nbsp;/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

// Parse the "Questions fréquentes" section of the article's HTML into Q/A pairs
// for FAQPage structured data. Returns [] when the article has no FAQ section.
function extractFaq(html: string): { q: string; a: string }[] {
  const h2 = html.match(/<h2[^>]*>([^<]*questions?\s+fr[eé]quentes[^<]*)<\/h2>/i);
  if (!h2 || h2.index === undefined) return [];
  let rest = html.slice(h2.index + h2[0].length);
  const nextH2 = rest.search(/<h2[^>]*>/i);
  if (nextH2 !== -1) rest = rest.slice(0, nextH2);
  const items: { q: string; a: string }[] = [];
  const re = /<h3[^>]*>([\s\S]*?)<\/h3>([\s\S]*?)(?=<h3[^>]*>|$)/gi;
  let m: RegExpExecArray | null;
  while ((m = re.exec(rest)) !== null) {
    const q = stripHtml(m[1]);
    const a = stripHtml(m[2]);
    if (q && a) items.push({ q, a });
  }
  return items;
}

export default function BlogArticle({ post, slug }: { post: BlogPost; slug: string }) {
  const url = `${SITE_URL}/${slug}`;
  const author = post.author || 'Cosycasa';
  const dateIso = post.updated_at || post.created_at || '';
  const dateLabel = dateIso ? DATE_FMT.format(new Date(dateIso)) : '';

  const faq = extractFaq(post.content || '');

  const articleLd: Record<string, unknown> = {
    '@context': 'https://schema.org',
    '@type': 'Article',
    headline: post.title,
    description: post.meta_description || post.excerpt || undefined,
    inLanguage: 'fr-FR',
    datePublished: post.created_at || undefined,
    dateModified: post.updated_at || post.created_at || undefined,
    author: { '@type': 'Organization', name: 'Cosy Casa', url: SITE_URL },
    publisher: {
      '@type': 'Organization',
      name: 'Cosy Casa',
      logo: { '@type': 'ImageObject', url: `${SITE_URL}/cosycasa-logo.png` },
    },
    mainEntityOfPage: { '@type': 'WebPage', '@id': url },
    image: post.hero_image || `${SITE_URL}/og-image.png`,
  };

  const breadcrumbLd = {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Accueil', item: SITE_URL },
      { '@type': 'ListItem', position: 2, name: 'Blog', item: `${SITE_URL}/blog-conciergerie-corse` },
      { '@type': 'ListItem', position: 3, name: post.title, item: url },
    ],
  };

  const faqLd = faq.length
    ? {
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        mainEntity: faq.map((f) => ({
          '@type': 'Question',
          name: f.q,
          acceptedAnswer: { '@type': 'Answer', text: f.a },
        })),
      }
    : null;

  return (
    <div>
      <JsonLd data={articleLd} />
      <JsonLd data={breadcrumbLd} />
      {faqLd && <JsonLd data={faqLd} />}

      {post.hero_image ? (
        <section
          className="relative min-h-[50vh] flex items-end bg-cover bg-center pt-36"
          style={{ backgroundImage: `url(${post.hero_image})` }}
        >
          <div className="absolute inset-0 bg-gradient-to-t from-black/70 to-black/20" />
          <div className="relative z-10 orso-container pb-12">
            <p className="text-white/60 text-xs uppercase tracking-widest mb-3">
              {author}
              {dateLabel && (
                <>
                  {' · '}
                  <time dateTime={dateIso}>Mis à jour le {dateLabel}</time>
                </>
              )}
            </p>
            <h1 className="font-serif text-3xl sm:text-4xl lg:text-5xl text-white">{post.title}</h1>
          </div>
        </section>
      ) : (
        <section className="pt-40 pb-12 bg-[#2e2e2e]">
          <div className="orso-container">
            <p className="text-white/60 text-xs uppercase tracking-widest mb-3">
              {author}
              {dateLabel && (
                <>
                  {' · '}
                  <time dateTime={dateIso}>Mis à jour le {dateLabel}</time>
                </>
              )}
            </p>
            <h1 className="font-serif text-3xl sm:text-4xl lg:text-5xl text-white">{post.title}</h1>
          </div>
        </section>
      )}

      <article className="orso-section bg-white">
        <div className="orso-container max-w-3xl mx-auto">
          {post.excerpt && (
            <p className="text-xl font-light text-gray-600 mb-10 pb-10 border-b border-gray-100 leading-relaxed">
              {post.excerpt}
            </p>
          )}
          <div
            className="prose prose-lg max-w-none font-light text-gray-700 leading-relaxed [&_h2]:font-serif [&_h2]:text-2xl [&_h2]:md:text-3xl [&_h2]:text-[#2e2e2e] [&_h2]:mt-10 [&_h2]:mb-5 [&_h3]:font-serif [&_h3]:text-xl [&_h3]:text-[#2e2e2e] [&_h3]:mt-8 [&_h3]:mb-4 [&_p]:mb-5 [&_ul]:space-y-2 [&_li]:ml-4"
            dangerouslySetInnerHTML={{ __html: post.content || '' }}
          />
          <div className="mt-16 pt-12 border-t border-gray-200 text-center">
            <h3 className="font-serif text-2xl text-[#2e2e2e] mb-6">Prendre rendez-vous</h3>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link href="/contact-conciergerie-cosy-casa">
                <Button className="orso-btn-primary">
                  Contact
                  <ArrowRight className="ml-2 h-4 w-4" strokeWidth={1.5} />
                </Button>
              </Link>
              <Link href="/conciergerie">
                <Button className="orso-btn-secondary">Conciergerie</Button>
              </Link>
            </div>
          </div>
        </div>
      </article>
    </div>
  );
}

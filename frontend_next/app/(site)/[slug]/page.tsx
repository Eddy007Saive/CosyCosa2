import type { Metadata } from 'next';
import { SITE_URL } from '@/lib/seo';
import BlogArticle, { type BlogPost } from './BlogArticle';
import SectorPageClient from './SectorPageClient';

const API_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';

// Server-side fetch of a blog post. Returns null for non-blog slugs (sector
// pages) or on any transient backend error, in which case the client component
// takes over and resolves the slug itself.
async function fetchBlogPost(slug: string): Promise<BlogPost | null> {
  try {
    const res = await fetch(`${API_URL}/api/blog/${encodeURIComponent(slug)}`, {
      next: { revalidate: 300 },
    });
    if (!res.ok) return null;
    const data = await res.json();
    return data && data.slug ? (data as BlogPost) : null;
  } catch {
    return null;
  }
}

export async function generateMetadata(
  { params }: { params: Promise<{ slug: string }> },
): Promise<Metadata> {
  const { slug } = await params;
  const post = await fetchBlogPost(slug);
  if (!post) return {};
  const title = post.meta_title || post.title;
  const description = post.meta_description || post.excerpt || '';
  const url = `${SITE_URL}/${slug}`;
  return {
    title,
    description,
    alternates: { canonical: url },
    openGraph: {
      title,
      description,
      url,
      type: 'article',
      siteName: 'Cosy Casa',
      locale: 'fr_FR',
      images: post.hero_image ? [{ url: post.hero_image }] : undefined,
    },
  };
}

export default async function SlugPage(
  { params }: { params: Promise<{ slug: string }> },
) {
  const { slug } = await params;
  const post = await fetchBlogPost(slug);
  if (post) return <BlogArticle post={post} slug={slug} />;
  return <SectorPageClient slug={slug} />;
}

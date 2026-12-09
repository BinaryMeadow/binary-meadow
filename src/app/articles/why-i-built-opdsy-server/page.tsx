import type { Metadata } from 'next';
import Image from 'next/image';
import Link from 'next/link';
import DownloadButtons from '@/components/DownloadButtons';
import { getApp } from '@/data/apps';
import {
  opdsServersArticle,
  opdsyServerArticle as article,
} from '@/data/articles';
import { company } from '@/lib/site';
import { JsonLd, articleSchema, breadcrumbSchema } from '@/lib/jsonld';
import styles from '../articles.module.css';

const url = `/articles/${article.slug}/`;
const opdsy = getApp('opdsy')!;
const server = getApp('opdsy-server')!;
const repo = server.repository!;
const quickStart = `${repo}/blob/main/docs/quick-start.md`;
const playStore = opdsy.downloads.find((d) => d.platform === 'android')!.href;
const appStore = opdsy.downloads.find((d) => d.platform === 'ios')!.href;
const webLibrary = server.screenshots.find((s) =>
  s.src.endsWith('/01-web-library.jpg'),
)!;

export const metadata: Metadata = {
  title: article.title,
  description: article.description,
  alternates: { canonical: url },
  openGraph: {
    type: 'article',
    title: article.title,
    description: article.description,
    url,
    publishedTime: article.published,
    authors: [company.founderName],
    images: ['/og/opdsy-server.png'],
  },
  twitter: {
    card: 'summary_large_image',
    title: article.title,
    description: article.description,
    images: ['/og/opdsy-server.png'],
  },
};

export default function WhyIBuiltOpdsyServerPage() {
  return (
    <article className={styles.article}>
      <JsonLd data={articleSchema(article)} />
      <JsonLd
        data={breadcrumbSchema([
          { name: 'Home', url: `${company.url}/` },
          { name: 'Articles', url: `${company.url}/articles/` },
          { name: article.title, url: `${company.url}${url}` },
        ])}
      />
      <Link href="/articles/" className={styles.back}>
        All articles
      </Link>

      <header className={styles.hero}>
        <h1>{article.title}</h1>
        <p className={styles.lead}>
          I make <Link href="/apps/opdsy/">OPDSy</Link>, an OPDS reading app
          for Android and iOS. Today I am open sourcing the server I built
          alongside it, <Link href="/apps/opdsy-server/">OPDSy Server</Link>.
          It is free, Apache 2.0 licensed and runs as a single Docker
          container. This is the story of why the world got one more OPDS
          server, and why I think it was worth it.
        </p>
        <p className={styles.byline}>
          By <a href={company.founderUrl}>{company.founderName}</a>
          {' · '}
          <time dateTime={article.published}>9 December 2026</time>
        </p>
      </header>

      <div className={styles.body}>
        <section id="ubooquity">
          <h2>It started with Ubooquity</h2>
          <p>
            OPDSy began life as a client for Ubooquity, for the simple reason
            that Ubooquity was what I ran at home. It is very good at one
            thing in particular: you point it at your folders and it serves
            them exactly as they are. No importing, no reshuffling, no
            surprise reorganisation of a folder tree you spent years getting
            just right.
          </p>
          <p>
            Then people started asking for other servers. So I added
            BookOrbit, then Komga, Kavita, Calibre-Web, Grimmory and others.
            Each one taught me something, and I wrote most of it up in my{' '}
            <Link href={`/articles/${opdsServersArticle.slug}/`}>
              honest comparison of OPDS servers
            </Link>
            .
          </p>
          <p>
            But the more servers I supported, the more I ran into the same
            walls. An OPDS app can only be as good as the server on the other
            end, and more and more of my time went on working around what
            servers could not do rather than building what readers actually
            wanted.
          </p>
        </section>

        <section id="reasons">
          <h2>Why I built it</h2>
          <ol>
            <li>
              <strong>OPDS 2.0 is barely supported.</strong> As someone
              building an app for Android and iOS, I wanted to build on OPDS
              2.0: JSON feeds, proper search, facets and authentication. Where
              servers support it at all, the support is often partial, so
              apps end up falling back to OPDS 1.2.
            </li>
            <li>
              <strong>Reading progress.</strong> I would get disappointed
              emails saying progress did not sync with Grimmory, which does
              not support reading sync through the OPDS standards the way
              Komga does. From the reader’s side it simply looks like the app
              is broken. From my side it looks like a very full inbox.
            </li>
            <li>
              <strong>Folders or a managed library, never both.</strong>{' '}
              Nothing I found let you keep a Ubooquity style “serve my folders
              as they are” library alongside a managed library that files
              books by author and series. I wanted both, chosen per library.
            </li>
            <li>
              <strong>Cluttered interfaces.</strong> Some servers do a great
              deal, but their admin pages and web libraries are a mess. I
              wanted something calm, where you can always find your way
              around. The OPDSy apps have always taken a lot of inspiration
              from things like Plex, and the server is no different.
            </li>
            <li>
              <strong>Audiobooks are an afterthought.</strong> Most servers do
              not handle them at all, and others cannot cope with an
              audiobook that is split across several files.
            </li>
            <li>
              <strong>Some servers have no OPDS 2.0 or OPDS-PSE at
              all.</strong>{' '}
              Their users miss out on everything that comes with them,
              whichever app they use.
            </li>
          </ol>
          <p>
            That is a lot of reasons. At some point a list of complaints
            stops being a list of complaints and quietly turns into a
            requirements document. Before I built my own server I was running
            Ubooquity and BookOrbit side by side. I have now retired both and
            run OPDSy Server on its own.
          </p>
        </section>

        <section id="what-it-does">
          <h2>What it does</h2>
          <figure className={styles.figure}>
            <Image
              src={webLibrary.src}
              alt={webLibrary.alt}
              width={1280}
              height={800}
              sizes="(max-width: 900px) 100vw, 852px"
            />
            <figcaption>
              The web library home page. Calm was the brief, and I like to
              think it shows.
            </figcaption>
          </figure>
          <ul>
            <li>
              OPDS 2.0 and OPDS 1.2 from the same server, checked by an
              automated conformance suite on every build.
            </li>
            <li>
              Reading progress sync (OPDS Progression), so you pick up where
              you left off on any device.
            </li>
            <li>
              Ebooks (EPUB, PDF, MOBI, AZW3 and FB2), comics (CBZ, CBR, CB7
              and CBT, with ComicInfo.xml) and audiobooks (MP3 and M4B).
            </li>
            <li>
              Comics stream page by page (DiViNa and OPDS Page Streaming), so
              you do not have to download the whole archive first.
            </li>
            <li>
              Per library, you choose: leave your folders alone, let the
              server arrange them with a template, or mix the two.
            </li>
            <li>
              Users who can open only the libraries you choose, including
              kids’ accounts, and app passwords for each device that you can
              revoke at any time.
            </li>
            <li>
              A web library with a reader for EPUB, PDF and comics, an
              audiobook player, and natural sounding read aloud voices that
              run locally on your server.
            </li>
            <li>
              Optional online metadata from Open Library, Google Books, Apple
              Books, Hardcover, ComicVine and Audnexus. It stays off until you
              turn it on, and comes with field locks and rollback.
            </li>
            <li>
              Collections, a duplicate finder, uploads, an incoming folder and
              daily database backups.
            </li>
            <li>
              Runs on amd64 and arm64, as a non-root user, with no telemetry.
            </li>
          </ul>
          <p>
            If you would rather see it than read about it, there are{' '}
            <Link href="/apps/opdsy-server/#screenshots">
              screenshots on the OPDSy Server page
            </Link>
            .
          </p>
        </section>

        <section id="any-app">
          <h2>Free, and not just for my app</h2>
          <p>
            There is no paid tier, no account and no ads. The server works
            with any app that reads OPDS 1.2 or 2.0, so use whichever reader
            you like. You do not need to be wedded to mine, although I would
            of course be delighted.
          </p>
          <p>
            If you do want the full experience,{' '}
            <Link href="/apps/opdsy/">OPDSy</Link> goes beyond what the OPDS
            standards cover. As well as reading progress, your favourites,
            highlights, notes and bookmarks sync with the server, so they
            follow you between your phone, your tablet and the web library.
            OPDSy is available on <a href={playStore}>Google Play</a> and the{' '}
            <a href={appStore}>App Store</a>.
          </p>
        </section>

        <section id="get-started">
          <h2>Getting started</h2>
          <p>
            The <a href={quickStart}>quick start guide</a> takes about five
            minutes with Docker Compose. The source code and the rest of the
            documentation live on <a href={repo}>GitHub</a>.
          </p>
          <aside className={styles.banner} aria-label="Get OPDSy Server">
            <Link href="/apps/opdsy-server/" className={styles.bannerApp}>
              <Image
                src={server.icon}
                alt=""
                width={88}
                height={88}
                className={styles.bannerIcon}
              />
              <span>
                <strong>{server.name}</strong>
                <span>{server.tagline}</span>
              </span>
            </Link>
            <div className={styles.bannerBadge}>
              <DownloadButtons downloads={server.downloads} />
            </div>
          </aside>
        </section>

        <section id="feedback">
          <h2>Tell me what I got wrong</h2>
          <p>
            OPDSy Server is newly public, so I would really welcome feedback,
            bug reports and feature ideas. Issues and Discussions are open on{' '}
            <a href={repo}>GitHub</a>, or you can email me at{' '}
            <a href={`mailto:${company.email}`}>{company.email}</a>. I am
            happy to answer anything.
          </p>
        </section>
      </div>
    </article>
  );
}

export interface Article {
  slug: string;
  title: string;
  description: string;
  published: string;
  /** Link text for the card on the articles index. */
  readLabel: string;
}

export const opdsServersArticle: Article = {
  slug: 'best-opds-servers',
  title: 'Best OPDS Servers: An Honest Self-Hosted Comparison',
  description:
    'An honest comparison of seven self-hosted OPDS servers: comics, audiobooks, OPDS-PSE page streaming, OPDS 2.0, reading sync and how each organises your library.',
  published: '2026-10-17',
  readLabel: 'Read the comparison',
};

export const opdsyServerArticle: Article = {
  slug: 'why-i-built-opdsy-server',
  title: 'Why I Built My Own OPDS Server',
  description:
    'Why I built OPDSy Server, a free, open source OPDS 2.0 server for ebooks, comics and audiobooks, with reading progress sync. It runs in one Docker container.',
  published: '2026-12-09',
  readLabel: 'Read the story',
};

export const articles: Article[] = [opdsyServerArticle, opdsServersArticle];

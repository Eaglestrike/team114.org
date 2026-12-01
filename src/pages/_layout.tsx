import Footer from '../components/Footer';
import Nav from '../components/Nav';
import '../styles.css';

import type { ReactNode } from 'react';
type RootLayoutProps = { children: ReactNode };

export default async function RootLayout({ children }: RootLayoutProps) {
  const data = await getData();

  return (
    
    <div>
      <meta name="description" content={data.description} />
      <link rel="icon" type="image/png" href={data.icon} />
			<body >
				<Nav />
				{children}
				<Footer />
			</body>
    </div>
  );
}

const getData = async () => {
  const data = {
    description: 'An internet website!',
    icon: '/images/favicon.ico',
  };

  return data;
};

export const getConfig = async () => {
  return {
    render: 'static',
  } as const;
};


/*
import type { Metadata } from 'next';
import './globals.css';
import Nav from '@/app/components/Nav';
import Footer from '@/app/components/Footer';
import { inter } from './fonts';
import { Space_Grotesk} from "next/font/google"

export const metadata: Metadata = {
	title: 'Eaglestrike',
	description: 'Official page of the Team114 FRC team',
};

const space = Space_Grotesk({
	weight: '400',
	subsets: ['latin'],
})


export default function RootLayout({
	children,
}: Readonly<{
	children: React.ReactNode;
}>) {
	return (
		<html lang="en">
			<body className={space.className}>
				<Nav />
				{children}
				<Footer />
			</body>
		</html>
	);
}

*/
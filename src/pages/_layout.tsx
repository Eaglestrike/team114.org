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

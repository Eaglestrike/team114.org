'use client';
import { motion } from 'framer-motion';
import { useState, useEffect } from 'react';

export default function Nav() {
	const [lastScrollY, setLastScrollY] = useState(0);
	const [y, setY] = useState(0);
	const handleScroll = () => {
		if (typeof window !== 'undefined') {
			if (window.scrollY > lastScrollY) {
				setY(-100);
			} else {
				setY(0);
			}
			setLastScrollY(window.scrollY);
		}
	};
	useEffect(() => {
		window.addEventListener('scroll', handleScroll);
		return () => {
			window.removeEventListener('scroll', handleScroll);
		};
	}, [lastScrollY]);

	// No background on the wrapper below on purpose. framer-motion writes a transform
	// there, which makes it its own containing block and would put a slate-900 gear
	// tile out of phase with the page behind it. The nav paints the strip anyway.
	return (
		<motion.div
			className={'w-full fixed z-40'}
			animate={{ y }}
			transition={{ ease: 'easeOut', duration: 0.7 }}
		>
			<nav
				className={
					'flex flex-row grow justify-center gap-x-3 px-3 pt-4 pb-[18px] bg-slate-800 bg-opacity-95 ' +
					'uppercase text-white text-xs sm:text-base font-semibold sm:justify-end sm:gap-x-5 sm:px-4'
				}
			>
				<a href="/" className={'hover:text-sky-300 hover:font-extrabold hover:drop-shadow-lg'}>
					Home
				</a>
				<a href="/about" className={'hover:text-blue-300 hover:font-extrabold'}>
					About
				</a>
				<a href="/history" className={'hover:text-blue-300 hover:font-extrabold'}>
					History
				</a>
				<a href="/awards" className={'hover:text-blue-300 hover:font-extrabold'}>
					Awards
				</a>
				<a href="/sponsors" className={'hover:text-blue-300 hover:font-extrabold'}>
					Sponsors
				</a>
			</nav>
		</motion.div>
	);
}

'use client';
import { motion } from 'framer-motion';

export default function AboutBlurb() {
	return (
		<section className={'flex-row py-10 container mx-auto'}>
			<div className={'flex flex-col sm:flex-row h-96 gap-x-4 sm:gap-y-4'}>
				<div className={'relative flex-1'}>
					<img
						src={'/team_114.jpg'}
						alt={'team114'}
						// fill={true}
						className="absolute inset-0 w-full h-full"
						style={{ objectFit: 'contain' }}
						// quality={100}
					/>
				</div>

				<motion.div
					className={`flex-1 sm:text-xl mt-4 sm:mt-0`}
					style={{ justifyContent: 'flex-start' }}
					initial={{ x: 100 }}
					whileInView={{ x: 0 }}
					transition={{
						duration: 0.4,
						delay: 0,
						ease: 'easeOut',
					}}
					viewport={{once: true}}
				>
					<p className={'pt-7 mb-8 text-4xl font-bold text-left'}>About Us</p>
					<p>
						Team 114, also known as Eaglestrike, is the official robotics team of Los Altos High School. 
						Since 1997, Team 114 has fostered excellence in engineering, teamwork, and leadership, providing students with hands-on experience in STEM fields while promoting innovation, professionalism, and community engagement.
					</p>
					<a
						className={
							'inline-flex flex-row p-4 py-3 bg-white hover:bg-blue-600 rounded-full group justify-center items-center gap-x-3 my-8'
						}
						href={'/about'}
					>
						<p className={'text-black group-hover:text-white font-medium'}>Learn More</p>
						<svg
							xmlns="http://www.w3.org/2000/svg"
							width="16"
							height="16"
							fill="currentColor"
							className="bi bi-chevron-right fill-black group-hover:fill-white group-hover:stroke-white stroke-2 stroke-black group-hover:animate-pulse"
							viewBox="0 0 16 16"
						>
							<path
								fillRule="evenodd"
								d="M4.646 1.646a.5.5 0 0 1 .708 0l6 6a.5.5 0 0 1 0 .708l-6 6a.5.5 0 0 1-.708-.708L10.293 8 4.646 2.354a.5.5 0 0 1 0-.708"
							/>
						</svg>
					</a>
				</motion.div>
			</div>
		</section>
	);
}

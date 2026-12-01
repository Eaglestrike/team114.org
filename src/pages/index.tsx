import AboutBlurb from "../components/AboutBlurb";
import IntroSection from "../components/IntroSection";
import MeetTheRobot from "../components/MeetTheRobot";

export default async function HomePage() {
  return (
		<div className="bg-slate-900 text-white">
			<IntroSection />
			<AboutBlurb />
			<MeetTheRobot />
		</div>
  );
}
export const getConfig = async () => {
  return {
    render: 'static',
  } as const;
};

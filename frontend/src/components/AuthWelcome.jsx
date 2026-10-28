import { BrandMark } from './BrandMark';
export function AuthWelcome() {
  return <aside className="auth-welcome"><BrandMark className="h-14 w-14" iconClassName="h-9 w-9" /><p className="mt-6 text-sm font-semibold tracking-wide">CampusAid · Accessible student support</p><h2 className="mt-4 text-3xl lg:text-5xl font-bold leading-tight">More access.<br/>More opportunity.</h2><p className="mt-6 max-w-sm leading-relaxed">A place for students to request disability-related support, and for donors to help verified needs through institution-managed assistance.</p><div aria-hidden="true" className="mt-10 flex gap-3"><span className="h-2 w-16 rounded-full bg-teal-300"/><span className="h-2 w-8 rounded-full bg-teal-600"/></div></aside>;
}

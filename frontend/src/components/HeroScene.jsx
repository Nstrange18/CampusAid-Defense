import React, { useEffect, useRef, useState } from 'react';
import { BrandMark } from './BrandMark';

// Use the public embed URL issued by Spline, not an editor or .splinecode URL.
const sceneUrl = (() => {
  if (import.meta.env.VITE_OFFLINE_MODE === 'true') return null;
  try {
    const url = new URL(import.meta.env.VITE_SPLINE_PUBLIC_URL);
    return url.protocol === 'https:' && url.hostname === 'my.spline.design' ? url.href : null;
  } catch {
    return null;
  }
})();

export const HeroScene = () => {
  const container = useRef(null);
  const [visible, setVisible] = useState(false);
  const [motionAllowed, setMotionAllowed] = useState(false);

  useEffect(() => {
    const preference = window.matchMedia('(prefers-reduced-motion: reduce)');
    const updatePreference = () => setMotionAllowed(!preference.matches);
    updatePreference();
    preference.addEventListener('change', updatePreference);
    const observer = new IntersectionObserver(([entry]) => setVisible(entry.isIntersecting));
    if (container.current) observer.observe(container.current);
    return () => {
      preference.removeEventListener('change', updatePreference);
      observer.disconnect();
    };
  }, []);

  return (
    <div ref={container} className="aid-emblem-stage pb-3" aria-hidden="true">
      {sceneUrl && visible && motionAllowed ? (
        <iframe
          src={sceneUrl}
          title="Decorative CampusAid 3D scene"
          className="mx-auto h-48 w-full max-w-xs border-0"
          loading="lazy"
          tabIndex={-1}
          sandbox="allow-scripts allow-same-origin"
          referrerPolicy="no-referrer"
        />
      ) : (
        <div className="aid-emblem"><BrandMark className="h-14 w-14" iconClassName="h-10 w-10" /></div>
      )}
    </div>
  );
};

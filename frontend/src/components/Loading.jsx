import { BrandMark } from './BrandMark';

export function PageLoader({ message = 'Getting your workspace ready', fullScreen = false }) {
  return <div role="status" aria-live="polite" className={`aid-page-loader ${fullScreen ? 'aid-page-loader--screen' : ''}`}>
    <div aria-hidden="true" className="aid-loader-emblem"><span className="aid-loader-halo" /><BrandMark className="h-16 w-16" iconClassName="h-10 w-10" /></div>
    <p className="aid-loader-wordmark">CampusAid</p>
    <p className="aid-loader-message">{message}</p>
    <div aria-hidden="true" className="aid-loader-track"><span /></div>
  </div>;
}

function Shape({ className = '' }) {
  return <span className={`aid-skeleton-shape ${className}`} />;
}

export function ContentSkeleton({ variant = 'table', message = 'Loading your content' }) {
  const form = variant === 'form', cards = variant === 'cards', dashboard = variant === 'dashboard';
  return <div role="status" aria-live="polite" className="aid-skeleton">
    <p className="aid-skeleton-caption"><span aria-hidden="true" />{message}</p>
    <div aria-hidden="true" className="aid-skeleton-content">
      {form && <div className="aid-skeleton-steps">{Array.from({ length: 4 }, (_, i) => <div key={i}><Shape className="aid-skeleton-short" /><Shape /></div>)}</div>}
      {dashboard && <div className="aid-skeleton-cards">{Array.from({ length: 3 }, (_, i) => <div className="aid-skeleton-panel" key={i}><Shape className="aid-skeleton-short" /><Shape className="aid-skeleton-total" /></div>)}</div>}
      {cards ? <div className="aid-skeleton-cards">{Array.from({ length: 3 }, (_, i) => <div className="aid-skeleton-panel" key={i}><Shape className="aid-skeleton-image" /><Shape /><Shape className="aid-skeleton-short" /><Shape className="aid-skeleton-field" /></div>)}</div>
        : <div className="aid-skeleton-panel"><Shape className="aid-skeleton-heading" />{form
          ? <div className="aid-skeleton-fields">{Array.from({ length: 4 }, (_, i) => <div key={i} className={i === 3 ? 'aid-skeleton-wide' : ''}><Shape className="aid-skeleton-short" /><Shape className={i === 3 ? 'aid-skeleton-textarea' : 'aid-skeleton-field'} /></div>)}</div>
          : Array.from({ length: variant === 'conversation' ? 3 : 4 }, (_, i) => <div className="aid-skeleton-row" key={i}><Shape className="aid-skeleton-avatar" /><div><Shape /><Shape className="aid-skeleton-short" /></div><Shape className="aid-skeleton-badge" /></div>)}
        </div>}
    </div>
  </div>;
}

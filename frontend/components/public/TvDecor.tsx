'use client';

import React, { useEffect, useState } from 'react';
import type { TvAd } from '@/lib/types';

const AD_MS = 10_000;

/** Fits a picture of any size or shape into its frame: the whole image is shown (never cropped
 * or stretched) and a blurred copy of it fills whatever space is left. The parent sets the size. */
export function FitImage({ src, alt }: { src: string; alt: string }) {
  return (
    <div className="relative h-full w-full overflow-hidden">
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={src} alt="" aria-hidden="true" className="absolute inset-0 h-full w-full scale-125 object-cover opacity-70 blur-2xl" />
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={src} alt={alt} className="absolute inset-0 h-full w-full animate-fadeUp object-contain" />
    </div>
  );
}

/** Marigold-and-mango-leaf garland strung across the top of the lobby TV. */
export function Toran() {
  return (
    <div aria-hidden="true" className="pointer-events-none absolute inset-x-0 top-0 z-20 flex justify-between">
      {Array.from({ length: 33 }, (_, i) => {
        const long = i % 4 === 0;
        return (
          <svg key={i} width="58" height={long ? 74 : 48} viewBox={`0 0 58 ${long ? 74 : 48}`}
               className="-mx-1 origin-top animate-sway" style={{ animationDelay: `${(i % 7) * 0.35}s` }}>
            <path d="M0 3Q29 16 58 3" fill="none" stroke="#8a5a12" strokeWidth="2" />
            <path d="M29 10C17 22 19 34 29 44C39 34 41 22 29 10Z" fill="#2f7d32" />
            <path d="M29 12V40" stroke="#8bc34a" strokeWidth="1" />
            {long && [28, 44, 60].map((y, k) => <circle key={y} cx="29" cy={y} r="8" fill={k % 2 ? '#fbbf24' : '#f97316'} stroke="#b45309" strokeDasharray="2 2" />)}
            <circle cx="29" cy="11" r="11" fill={i % 2 ? '#fbbf24' : '#f97316'} stroke="#b45309" strokeWidth="2" strokeDasharray="3 2" />
            <circle cx="29" cy="11" r="4" fill="#fde68a" />
          </svg>
        );
      })}
    </div>
  );
}

/** A brass temple bell swinging on its chain. */
export function Bell({ className = '', delay = 0 }: { className?: string; delay?: number }) {
  return (
    <svg aria-hidden="true" width="60" height="170" viewBox="0 0 60 170" className={`pointer-events-none absolute z-10 origin-top animate-swing ${className}`} style={{ animationDelay: `${delay}s` }}>
      <path d="M30 0V108" stroke="#d4a017" strokeWidth="3" strokeDasharray="6 3" />
      <path d="M30 106c-14 0-18 14-19 28-1 9-4 13-8 17h54c-4-4-7-8-8-17-1-14-5-28-19-28z" fill="#e8b43a" stroke="#8a5a00" strokeWidth="2" />
      <path d="M3 151h54" stroke="#fde68a" strokeWidth="3" />
      <circle cx="30" cy="160" r="7" fill="#c98a12" />
    </svg>
  );
}

/** The temple's deity inside a slowly turning halo of light rays. */
export function Halo({ src }: { src: string }) {
  return (
    <div className="relative flex h-[38vh] w-[38vh] shrink-0 items-center justify-center">
      <div className="absolute inset-[-12%] animate-spinSlow rounded-full opacity-70"
           style={{ background: 'repeating-conic-gradient(rgba(251,191,36,0.55) 0deg 5deg, transparent 5deg 15deg)', maskImage: 'radial-gradient(circle, black 45%, transparent 72%)', WebkitMaskImage: 'radial-gradient(circle, black 45%, transparent 72%)', animationDuration: '60s' }} />
      <div className="absolute inset-0 animate-glowPulse rounded-full bg-amber-400/40 blur-3xl" />
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={src} alt="" className="relative h-[86%] w-[86%] animate-fadeUp rounded-full border-[6px] border-amber-300 bg-cream object-contain shadow-2xl" />
    </div>
  );
}

/** Rotating sponsor banner. With no running ad it invites advertisers instead. */
export function AdBanner({ ads, phone }: { ads: TvAd[]; phone: string | null | undefined }) {
  const [index, setIndex] = useState(0);
  useEffect(() => {
    const t = setInterval(() => setIndex((i) => i + 1), AD_MS);
    return () => clearInterval(t);
  }, []);
  const ad = ads.length ? ads[index % ads.length] : null;
  return (
    <div className="relative z-10 mx-12 mb-4 h-[15vh] overflow-hidden rounded-2xl border-4 border-amber-300 bg-cream shadow-2xl">
      {ad ? (
        <div key={ad.id} className="h-full animate-slideIn">
          <FitImage src={ad.image_url} alt={ad.advertiser} />
          <span className="absolute left-0 top-0 rounded-br-xl bg-maroon-dark px-4 py-1 text-lg font-semibold text-amber-200">Advertisement · {ad.advertiser}</span>
        </div>
      ) : (
        <div className="flex h-full items-center justify-center gap-8 bg-gradient-to-r from-amber-100 via-white to-amber-100 bg-[length:200%_auto] text-maroon-dark animate-shimmer">
          <p className="font-serif text-5xl font-bold">Your advertisement here</p>
          <p className="text-3xl">Reach every devotee{phone ? ` · Call ${phone}` : ' · Ask at the temple office'}</p>
        </div>
      )}
    </div>
  );
}

/** A sponsor's ad covering the whole TV for one scene. */
export function FullScreenAd({ ad }: { ad: TvAd }) {
  return (
    <div className="fixed inset-0 z-50 animate-slideIn bg-black">
      <FitImage src={ad.image_url} alt={ad.advertiser} />
      <span className="absolute left-0 top-0 rounded-br-2xl bg-maroon-dark/90 px-6 py-2 text-2xl font-semibold text-amber-200">Advertisement · {ad.advertiser}</span>
      <div className="absolute inset-x-0 bottom-0 h-2 bg-white/20"><div className="h-full animate-progress bg-amber-400" /></div>
    </div>
  );
}

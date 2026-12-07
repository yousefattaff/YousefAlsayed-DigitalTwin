'use client';

import Image from 'next/image';
import { Fragment, useEffect, useRef, useState, useSyncExternalStore } from 'react';
import { useModal } from '@/lib/useModal';
import { useReducedMotion } from '@/lib/useReducedMotion';

const navItems = [
  ['HOME', 'about'],
  ['EXPERTISE', 'expertise'],
  ['HISTORY', 'history'],
  ['PROJECTS', 'projects'],
  ['ACHIEVEMENTS', 'achievements'],
  ['RESUME', 'resume'],
  ['CONTACT', 'contact'],
] as const;

function subscribeToScroll(onChange: () => void) {
  window.addEventListener('scroll', onChange, { passive: true });
  return () => window.removeEventListener('scroll', onChange);
}

const getScrolled = () => window.scrollY > 24;
const getServerScrolled = () => false;

export default function Navbar() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const scrolled = useSyncExternalStore(subscribeToScroll, getScrolled, getServerScrolled);
  const menuRef = useRef<HTMLDivElement>(null);
  const reducedMotion = useReducedMotion();
  useModal(menuRef, mobileOpen, () => setMobileOpen(false));

  useEffect(() => {
    const desktop = window.matchMedia('(min-width: 1100px)');
    const handleResize = (event: MediaQueryListEvent) => {
      if (event.matches) setMobileOpen(false);
    };
    desktop.addEventListener('change', handleResize);
    return () => desktop.removeEventListener('change', handleResize);
  }, []);

  const scrollToSection = (sectionId: string) => {
    const el = document.getElementById(sectionId);
    if (el) {
      el.scrollIntoView({ behavior: reducedMotion ? 'auto' : 'smooth' });
    }
  };

  return (
    <>
      <header className={`navigation-bar-container${scrolled ? ' scrolled' : ''}`}>
        <div className="navigation-bar" id="navigation">
          <div className="nav-brand-group">
            <button
              type="button"
              className="nav-menu-toggle"
              onClick={() => setMobileOpen((open) => !open)}
              aria-label={mobileOpen ? 'Close mobile menu' : 'Open mobile menu'}
              aria-expanded={mobileOpen}
              aria-controls="mobile-navigation"
              aria-haspopup="dialog"
            >
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <line x1="3" y1="12" x2="21" y2="12" />
                <line x1="3" y1="6" x2="21" y2="6" />
                <line x1="3" y1="18" x2="21" y2="18" />
              </svg>
            </button>
            <button
              type="button"
              className="nav-brand-btn"
              onClick={() => scrollToSection('about')}
              aria-label="Scroll to top"
            >
              <span className="nav-brand-wordmark">YOUSEF ALSAYED</span>
            </button>

            <nav className="nav-desktop-links" aria-label="Primary navigation">
              {navItems.map(([label, id], index) => (
                <Fragment key={id}>
                  {index > 0 && (
                    <span className="nav-sep" aria-hidden="true">&gt;</span>
                  )}
                  <button
                    type="button"
                    className="nav-link-btn"
                    onClick={() => scrollToSection(id)}
                  >
                    {label}
                  </button>
                </Fragment>
              ))}
              <span className="nav-sep" aria-hidden="true">&gt;</span>
              <a href="mailto:yousefabuelkhear@gmail.com" className="nav-hire-inline">
                HIRE ME
              </a>
            </nav>
          </div>
        </div>
      </header>

      {mobileOpen && (
        <>
          <div
            className="fixed inset-0 bg-black/75 z-[1999]"
            role="presentation"
            onClick={() => setMobileOpen(false)}
          />
          <div
            ref={menuRef}
            id="mobile-navigation"
            className="navigation-bar-responsive"
            role="dialog"
            aria-modal="true"
            aria-labelledby="mobile-menu-title"
            tabIndex={-1}
          >
            <div className="mobile-menu-top">
              <Image
                src="/data/profile/yousef-avatar.svg?v=logo-v3"
                alt=""
                width={32}
                height={32}
                className="nav-brand-avatar"
              />
              <span id="mobile-menu-title">YOUSEF ALSAYED</span>
              <button type="button" className="mobile-menu-close" onClick={() => setMobileOpen(false)}>
                CLOSE
              </button>
            </div>
            <div className="mobile-nav-list">
              {navItems.map(([label, id]) => (
                <button
                  key={id}
                  type="button"
                  className="mobile-nav-btn"
                  onClick={() => {
                    scrollToSection(id);
                    setMobileOpen(false);
                  }}
                >
                  {label}
                </button>
              ))}
              <a
                href="mailto:yousefabuelkhear@gmail.com"
                className="mobile-nav-btn mobile-nav-twin"
                onClick={() => setMobileOpen(false)}
              >
                HIRE ME →
              </a>
            </div>
          </div>
        </>
      )}
    </>
  );
}

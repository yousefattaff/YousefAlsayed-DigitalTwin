'use client';

import Image from 'next/image';
import { useState } from 'react';
import { LinkedinIcon, GithubIcon } from './Icons';
import type { HomeProfile } from './HomeClient';

export default function Hero({ profile }: { profile: HomeProfile }) {
  const [flipped, setFlipped] = useState(false);

  return (
    <section className="hero-wrapper" id="about" style={{ width: '100%', maxWidth: '100%' }}>
      <div className="about-section">
        <div className="content">
          <div className="hero-eyebrow-pill">
            <span>AI ENGINEER {'//'} LLM APPLICATIONS &amp; AUTOMATION</span>
          </div>

          <h1>
            <span className="hero-greeting">HELLO, I&apos;M</span>
            <span className="hero-name">{profile.displayName}</span>
          </h1>
          <p>
            AI Engineer building LLM applications, RAG systems, and workflow automation with Python and AWS. AWS Certified AI Practitioner.
          </p>

          <div className="hero-cta-row">
            <a
              href="mailto:yousefabuelkhear@gmail.com"
              className="brutal-btn brutal-btn-primary"
            >
              HIRE ME →
            </a>
            <a
              href="#projects"
              className="brutal-btn brutal-btn-secondary"
            >
              EXPLORE PROJECTS ↓
            </a>
            <a
              href="#twin"
              className="brutal-btn brutal-btn-outline"
            >
              CHAT WITH MY TWIN
            </a>
          </div>

          <div className="social_icons">
            <a
              href={profile.githubUrl}
              target="_blank"
              rel="noreferrer"
              aria-label="GitHub"
            >
              <GithubIcon size={24} />
            </a>
            <a
              href={profile.linkedinUrl}
              target="_blank"
              rel="noreferrer"
              aria-label="LinkedIn"
            >
              <LinkedinIcon size={24} />
            </a>
          </div>

          <div className="mobile_social_icons">
            <a
              href={profile.githubUrl}
              target="_blank"
              rel="noreferrer"
              aria-label="GitHub"
            >
              <GithubIcon size={24} />
            </a>
            <a
              href={profile.linkedinUrl}
              target="_blank"
              rel="noreferrer"
              aria-label="LinkedIn"
            >
              <LinkedinIcon size={24} />
            </a>
          </div>
        </div>

        <div className="image-wrapper">
          <div className="hero-brutal-card">
            <button
              type="button"
              className={`hero-portrait-frame hero-flip-trigger${flipped ? ' is-flipped' : ''}`}
              onClick={() => setFlipped((value) => !value)}
              aria-pressed={flipped}
              aria-label={flipped ? 'Show real photo of Yousef' : 'Flip portrait to illustrated avatar'}
            >
              <span className="hero-flip-inner">
                <span className="hero-flip-face hero-flip-front">
                  <Image
                    src={profile.avatarUrl}
                    alt={profile.displayName}
                    width={360}
                    height={360}
                    priority
                  />
                </span>
                <span className="hero-flip-face hero-flip-back">
                  <Image
                    src="/data/profile/yousef-avatar.svg?v=logo-v3"
                    alt="Illustrated avatar of Yousef Alsayed"
                    width={360}
                    height={360}
                  />
                </span>
              </span>
            </button>
            <a href="#twin" className="hero-avatar-sticker" aria-label="Jump to Yousef's AI Digital Twin">
              <Image
                src="/data/profile/yousef-avatar.svg?v=logo-v3"
                alt="Illustrated avatar of Yousef"
                width={56}
                height={56}
              />
              <div className="hero-avatar-sticker-copy">
                <strong>AI Digital Twin</strong>
                <span>Click face to flip · Click here to chat →</span>
              </div>
            </a>
          </div>
        </div>
      </div>
    </section>
  );
}

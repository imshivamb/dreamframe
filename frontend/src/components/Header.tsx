import React from 'react';
import '../styles/components/Header.css';

const Header: React.FC = () => {
  return (
    <header className="header">
      <div className="header__brand">
        <h1 className="header__logo">
          Dream<span className="header__logo-accent">Frame</span>
        </h1>
        <span className="header__tagline">Your stories, illustrated.</span>
      </div>
    </header>
  );
};

export default Header;

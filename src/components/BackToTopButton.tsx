import { useState, useEffect } from 'react';
import { ChevronUp, ArrowUp } from 'lucide-react';
import { Button } from './ui/button';

const BackToTopButton = () => {
  const [isVisible, setIsVisible] = useState(false);
  const [isHovered, setIsHovered] = useState(false);

  // Show button when page is scrolled down
  useEffect(() => {
    const toggleVisibility = () => {
      if (window.pageYOffset > 300) {
        setIsVisible(true);
      } else {
        setIsVisible(false);
      }
    };

    window.addEventListener('scroll', toggleVisibility);
    return () => window.removeEventListener('scroll', toggleVisibility);
  }, []);

  // Scroll to top function
  const scrollToTop = () => {
    window.scrollTo({
      top: 0,
      behavior: 'smooth'
    });
  };

  return (
    <>
      {isVisible && (
        <div className="fixed bottom-6 right-6 z-50">
          {/* Animated background circle */}
          <div className="absolute inset-0 bg-primary/20 rounded-full animate-ping"></div>
          <div className="absolute inset-0 bg-primary/10 rounded-full animate-pulse"></div>
          
          {/* Main button */}
          <Button
            onClick={scrollToTop}
            onMouseEnter={() => setIsHovered(true)}
            onMouseLeave={() => setIsHovered(false)}
            className={`
              relative bg-gradient-to-br from-primary to-primary/80 
              hover:from-primary/90 hover:to-primary/70 
              text-primary-foreground rounded-full w-14 h-14 p-0 
              shadow-2xl hover:shadow-3xl 
              transition-all duration-500 ease-out
              transform hover:scale-110 active:scale-95
              border-2 border-primary-foreground/20
              hover:border-primary-foreground/40
              backdrop-blur-sm
              ${isVisible ? 'animate-in slide-in-from-bottom-4 fade-in duration-500' : ''}
            `}
            aria-label="Back to top"
          >
            {/* Animated icon */}
            <div className="relative">
              <ChevronUp 
                className={`h-6 w-6 transition-all duration-300 ${
                  isHovered ? 'transform -translate-y-1' : ''
                }`} 
              />
              <ArrowUp 
                className={`absolute inset-0 h-6 w-6 transition-all duration-300 ${
                  isHovered ? 'opacity-100 transform translate-y-0' : 'opacity-0 transform translate-y-2'
                }`} 
              />
            </div>
            
            {/* Ripple effect on click */}
            <div className="absolute inset-0 rounded-full overflow-hidden">
              <div className="absolute inset-0 bg-white/20 rounded-full scale-0 hover:scale-100 transition-transform duration-300"></div>
            </div>
          </Button>
          
          {/* Floating particles effect */}
          <div className="absolute -top-2 -right-2 w-3 h-3 bg-primary/60 rounded-full animate-bounce delay-100"></div>
          <div className="absolute -bottom-1 -left-1 w-2 h-2 bg-primary/40 rounded-full animate-bounce delay-200"></div>
          <div className="absolute top-1 -left-3 w-1.5 h-1.5 bg-primary/30 rounded-full animate-bounce delay-300"></div>
        </div>
      )}
    </>
  );
};

export default BackToTopButton;

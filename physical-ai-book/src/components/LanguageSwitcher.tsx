import React, { useState, useEffect, createContext, useContext } from 'react';

interface LanguageContextType {
  currentLanguage: string;
  supportedLanguages: string[];
  switchLanguage: (lang: string) => void;
  translateContent: (text: string) => Promise<string>;
}

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

const LanguageProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [currentLanguage, setCurrentLanguage] = useState<string>('en');
  const [loading, setLoading] = useState<boolean>(false);

  const supportedLanguages = ['en', 'ur']; // English and Urdu

  const switchLanguage = async (lang: string) => {
    if (!supportedLanguages.includes(lang)) {
      console.error(`Language ${lang} is not supported`);
      return;
    }

    setLoading(true);

    // In a real implementation, we would fetch translated content here
    // For now, we'll just update the language state
    setCurrentLanguage(lang);

    // Update HTML lang attribute for accessibility
    document.documentElement.lang = lang;

    setLoading(false);
  };

  const translateContent = async (text: string): Promise<string> => {
    // In a real implementation, this would call the backend translation API
    // For now, return the original text if English, or a placeholder if Urdu
    if (currentLanguage === 'ur') {
      // This would be replaced with an actual API call to the backend
      try {
        const response = await fetch(`${process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000'}/api/translate`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            text,
            target_language: 'ur',
            source_language: 'en'
          }),
        });

        if (response.ok) {
          const data = await response.json();
          return data.translated_text;
        }
      } catch (error) {
        console.error('Translation failed:', error);
      }
    }

    return text; // Return original if translation not needed or failed
  };

  useEffect(() => {
    // Set initial language based on user preference or browser settings
    const savedLanguage = localStorage.getItem('preferred_language');
    if (savedLanguage && supportedLanguages.includes(savedLanguage)) {
      setCurrentLanguage(savedLanguage);
      document.documentElement.lang = savedLanguage;
    }
  }, []);

  useEffect(() => {
    // Save user preference
    localStorage.setItem('preferred_language', currentLanguage);
  }, [currentLanguage]);

  const value = {
    currentLanguage,
    supportedLanguages,
    switchLanguage,
    translateContent
  };

  return (
    <LanguageContext.Provider value={value}>
      {children}
    </LanguageContext.Provider>
  );
};

const useLanguage = (): LanguageContextType => {
  const context = useContext(LanguageContext);
  if (context === undefined) {
    throw new Error('useLanguage must be used within a LanguageProvider');
  }
  return context;
};

// Language switcher component
const LanguageSwitcher: React.FC = () => {
  const { currentLanguage, supportedLanguages, switchLanguage } = useLanguage();
  const [loading, setLoading] = useState(false);

  const handleLanguageChange = async (e: React.ChangeEvent<HTMLSelectElement>) => {
    const newLanguage = e.target.value;
    setLoading(true);
    await switchLanguage(newLanguage);
    setLoading(false);
  };

  const getLanguageName = (code: string): string => {
    const names: Record<string, string> = {
      'en': 'English',
      'ur': 'Urdu'
    };
    return names[code] || code;
  };

  return (
    <div className="language-switcher">
      <label htmlFor="language-select" className="mr-2">
        Language:
      </label>
      <select
        id="language-select"
        value={currentLanguage}
        onChange={handleLanguageChange}
        disabled={loading}
        className="border rounded px-2 py-1"
        aria-label="Select language"
      >
        {supportedLanguages.map(lang => (
          <option key={lang} value={lang}>
            {getLanguageName(lang)}
          </option>
        ))}
      </select>
      {loading && <span className="ml-2">Translating...</span>}
    </div>
  );
};

export { LanguageProvider, LanguageSwitcher, useLanguage };
import { useEffect, useRef, useState } from 'react';

const AUDIO_MAP: Record<string, string> = {
  rain: 'https://cdn.pixabay.com/download/audio/2022/03/15/audio_2d8327d6d1.mp3', // Note: use actual assets in production, place holding for demo
  wind: 'https://cdn.pixabay.com/download/audio/2021/08/04/audio_330cfba23c.mp3',
  crowd: 'https://cdn.pixabay.com/download/audio/2022/01/18/audio_d0a13f69d2.mp3',
  action: 'https://cdn.pixabay.com/download/audio/2022/03/10/audio_c8c8a73467.mp3',
  silence: '',
};

function guessAudioType(ambientDesc: string | undefined): string {
  if (!ambientDesc) return 'silence';
  const text = ambientDesc.toLowerCase();
  if (text.includes('rain') || text.includes('water') || text.includes('storm')) return 'rain';
  if (text.includes('wind') || text.includes('breeze') || text.includes('howl')) return 'wind';
  if (text.includes('crowd') || text.includes('market') || text.includes('city') || text.includes('people')) return 'crowd';
  if (text.includes('action') || text.includes('fight') || text.includes('fire')) return 'action';
  return 'silence';
}

export function useAmbientAudio(ambientDesc?: string, isVisible?: boolean) {
  const [isPlaying, setIsPlaying] = useState(false);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  useEffect(() => {
    const audioType = guessAudioType(ambientDesc);
    const src = AUDIO_MAP[audioType];

    if (!src) {
       if (audioRef.current) {
         audioRef.current.pause();
       }
       return;
    }

    if (!audioRef.current) {
      audioRef.current = new Audio(src);
      audioRef.current.loop = true;
      audioRef.current.volume = 0; // start at 0 for fade in
    } else if (audioRef.current.src !== src) {
      audioRef.current.src = src;
    }

    const audio = audioRef.current;

    if (isVisible) {
      audio.play().then(() => {
         setIsPlaying(true);
         // Fade in
         let vol = 0;
         const fade = setInterval(() => {
            vol += 0.05;
            if (vol >= 0.4) {
               audio.volume = 0.4; // Max volume 40%
               clearInterval(fade);
            } else {
               audio.volume = vol;
            }
         }, 100);
      }).catch(e => console.warn('Audio auto-play prevented:', e));
    } else {
      // Fade out
      if (!audio.paused && audio.volume > 0) {
         let vol = audio.volume;
         const fade = setInterval(() => {
            vol -= 0.05;
            if (vol <= 0) {
               audio.volume = 0;
               audio.pause();
               setIsPlaying(false);
               clearInterval(fade);
            } else {
               audio.volume = vol;
            }
         }, 100);
      }
    }

    return () => {
       // Cleanup fade on unmount
       if (audioRef.current) {
          audioRef.current.pause();
       }
    };
  }, [ambientDesc, isVisible]);

  return { isPlaying };
}

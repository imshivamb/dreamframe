import { useCallback, useState } from 'react';
// @ts-ignore - The types might take a moment to be picked up by the IDE
import html2canvas from 'html2canvas';

export function useExport() {
  const [isExporting, setIsExporting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const exportAsPng = useCallback(async (elementId: string, filename: string = 'dreamframe-story.png') => {
    try {
      setIsExporting(true);
      setError(null);

      const element = document.getElementById(elementId);
      if (!element) {
        throw new Error(`Element with id ${elementId} not found`);
      }

      const originalScrollY = window.scrollY;
      window.scrollTo(0, 0);

      // Briefly adjust styles if needed to make sure it captures well
      const originalTransform = element.style.transform;
      element.style.transform = 'none';

      const canvas = await html2canvas(element, {
        useCORS: true,
        allowTaint: true,
        background: '#08080d',
        // @ts-ignore
        scale: 2, // Higher resolution
        scrollY: -window.scrollY,
        windowWidth: document.documentElement.offsetWidth,
        windowHeight: document.documentElement.scrollHeight
      });

      element.style.transform = originalTransform;
      window.scrollTo(0, originalScrollY);

      // Create download link
      const image = canvas.toDataURL('image/png');
      const link = document.createElement('a');
      link.download = filename;
      link.href = image;
      link.click();

    } catch (err) {
      console.error('Export failed:', err);
      setError('Failed to export image. Please try again.');
    } finally {
      setIsExporting(false);
    }
  }, []);

  return { exportAsPng, isExporting, error };
}

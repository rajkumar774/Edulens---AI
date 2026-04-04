import { useEffect } from 'react';
import { useMotionValue, useSpring, useReducedMotion } from 'framer-motion';

/**
 * Tracks mouse position globally to drive 3D depth layers.
 * Best used on wrapping containers like Hero sections.
 * 
 * @param {number} [intensity=30] - Max pixel offset limits
 * @returns {Object} mouseX and mouseY spring values
 */
export const useMouseParallax = (intensity = 30) => {
    const shouldReduceMotion = useReducedMotion();

    const mouseX = useMotionValue(0);
    const mouseY = useMotionValue(0);

    const springConfig = { stiffness: 100, damping: 20 };
    const springX = useSpring(mouseX, springConfig);
    const springY = useSpring(mouseY, springConfig);

    useEffect(() => {
        if (shouldReduceMotion) return;

        let animationFrameId;

        const handleMouseMove = (e) => {
            animationFrameId = requestAnimationFrame(() => {
                const width = window.innerWidth;
                const height = window.innerHeight;

                // Calculate percentage offset from center (-0.5 to 0.5), applied to intensity
                const xOffset = (e.clientX / width - 0.5) * intensity;
                const yOffset = (e.clientY / height - 0.5) * intensity;

                mouseX.set(xOffset);
                mouseY.set(yOffset);
            });
        };

        window.addEventListener('mousemove', handleMouseMove);
        return () => {
            window.removeEventListener('mousemove', handleMouseMove);
            if (animationFrameId) cancelAnimationFrame(animationFrameId);
        };
    }, [mouseX, mouseY, intensity, shouldReduceMotion]);

    return { mouseX: springX, mouseY: springY };
};

/*
USAGE EXAMPLE:
import { motion, useTransform } from 'framer-motion';
import { useMouseParallax } from './useMouseParallax';

export const InteractiveHero = () => {
    const { mouseX, mouseY } = useMouseParallax(30);

    // Apply specific depth multipliers for true 3D parallax
    const titleX = useTransform(mouseX, x => x * 0.1);
    const titleY = useTransform(mouseY, y => y * 0.1);
    
    const blobX = useTransform(mouseX, x => x * 0.6);
    const blobY = useTransform(mouseY, y => y * 0.6);

    return (
        <section className="hero">
            <motion.div style={{ x: blobX, y: blobY, willChange: 'transform' }} className="bg-blob" />
            <motion.h1 style={{ x: titleX, y: titleY, willChange: 'transform' }}>
                Zero Gravity Ideas
            </motion.h1>
        </section>
    );
};
*/

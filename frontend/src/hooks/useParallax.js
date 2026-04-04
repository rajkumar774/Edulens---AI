import { useTransform, useReducedMotion } from 'framer-motion';

/**
 * Hook to apply parallax scrolling effects to an element.
 * 
 * @param {import('framer-motion').MotionValue<number>} scrollY - The scroll tracking motion value
 * @param {number} [distance=200] - Total pixel distance to translate during a 1000px scroll
 * @returns {import('framer-motion').MotionValue<number>} - Transform value for the Y axis
 */
export const useParallax = (scrollY, distance = 200) => {
    const shouldReduceMotion = useReducedMotion();

    // Calculate the parallax transform using [startScroll, endScroll] mapping
    const yParallax = useTransform(scrollY, [0, 1000], [0, -distance]);
    const yStatic = useTransform(scrollY, [0, 1], [0, 0]);

    return shouldReduceMotion ? yStatic : yParallax;
};

/*
USAGE EXAMPLE:
import { useRef } from 'react';
import { motion, useScroll } from 'framer-motion';
import { useParallax } from './useParallax';

export const LayeredBackground = () => {
    // Note: use smooth: 0.1 for buttery scroll
    const { scrollY } = useScroll({ smooth: 0.1 });
    
    const bgY = useParallax(scrollY, 200); // Slowest (Depth -3)
    const midY = useParallax(scrollY, 400); // Mid (Depth -2)

    return (
        <div style={{ position: 'relative', overflow: 'hidden' }}>
            <motion.div style={{ y: bgY, willChange: 'transform' }} className="layer-bg">
                Background Imagery
            </motion.div>
            <motion.div style={{ y: midY, willChange: 'transform' }} className="layer-mid">
                Floating Blobs
            </motion.div>
        </div>
    );
};
*/

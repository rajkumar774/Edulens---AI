import { useCallback, useState } from 'react';
import { useMotionValue, useSpring, useMotionTemplate, useReducedMotion, useTransform } from 'framer-motion';

/**
 * Hook to apply an interactive 3D tilt and dynamic shadow offset.
 * 
 * @param {number} [tiltIntensity=20] - Maximum rotation block (degrees)
 * @param {number} [shadowIntensity=2] - Multiplier for depth shadow travel
 * @returns {Object} Props to spread onto elements: `handlers`, `tiltStyle`, `shineStyle`
 */
export const use3DTilt = (tiltIntensity = 20, shadowIntensity = 2) => {
    const shouldReduceMotion = useReducedMotion();

    const rotateX = useMotionValue(0);
    const rotateY = useMotionValue(0);
    // Used for mapping realistic shine effect centers across elements
    const mousePos = useMotionValue({ x: 50, y: 50 });

    const springConfig = { stiffness: 300, damping: 30 };
    const springX = useSpring(rotateX, springConfig);
    const springY = useSpring(rotateY, springConfig);

    const [isHovered, setIsHovered] = useState(false);

    const handleMouseMove = useCallback((e) => {
        if (shouldReduceMotion) return;

        const rect = e.currentTarget.getBoundingClientRect();
        const width = rect.width;
        const height = rect.height;

        const offsetX = e.clientX - rect.left;
        const offsetY = e.clientY - rect.top;

        // Calculate offset relative to center (-0.5 to 0.5)
        const xPct = offsetX / width - 0.5;
        const yPct = offsetY / height - 0.5;

        // Pitch and Yaw logic
        rotateX.set(yPct * tiltIntensity);
        rotateY.set(xPct * -tiltIntensity);

        // Update shine center
        mousePos.set({ x: (offsetX / width) * 100, y: (offsetY / height) * 100 });
    }, [rotateX, rotateY, mousePos, tiltIntensity, shouldReduceMotion]);

    const handleMouseEnter = useCallback(() => setIsHovered(true), []);

    const handleMouseLeave = useCallback(() => {
        if (shouldReduceMotion) return;
        rotateX.set(0);
        rotateY.set(0);
        setIsHovered(false);
    }, [rotateX, rotateY, shouldReduceMotion]);

    // Calculate dynamic shadow: shadow moves opposite to tilt source
    const shadowX = useTransform(springY, y => y * shadowIntensity);
    const shadowY = useTransform(springX, x => x * shadowIntensity);
    const boxShadow = useMotionTemplate`${shadowX}px ${shadowY}px 40px rgba(0,0,0,0.4)`;

    // Shine gradient motion template simulating light ray deflection
    const shineX = useTransform(mousePos, pos => pos.x);
    const shineY = useTransform(mousePos, pos => pos.y);
    const shineGradient = useMotionTemplate`radial-gradient(circle at ${shineX}% ${shineY}%, rgba(255,255,255,0.15) 0%, rgba(255,255,255,0) 60%)`;

    return {
        handlers: {
            onMouseMove: handleMouseMove,
            onMouseEnter: handleMouseEnter,
            onMouseLeave: handleMouseLeave,
        },
        tiltStyle: {
            rotateX: springX,
            rotateY: springY,
            boxShadow,
            transformStyle: "preserve-3d",
            perspective: 1000,
            willChange: "transform, box-shadow"
        },
        shineStyle: {
            position: 'absolute',
            top: 0, left: 0, right: 0, bottom: 0,
            backgroundImage: shineGradient,
            opacity: isHovered ? 1 : 0,
            transition: 'opacity 0.3s ease',
            pointerEvents: 'none',
            zIndex: 10,
            mixBlendMode: 'overlay', // Enhances color dodging over imagery
            borderRadius: 'inherit'
        }
    };
};

/*
USAGE EXAMPLE:
import { motion } from 'framer-motion';
import { use3DTilt } from './use3DTilt';

export const TiltCard = ({ children }) => {
    const { handlers, tiltStyle, shineStyle } = use3DTilt(15, 2);

    return (
        <motion.div 
            {...handlers}
            style={tiltStyle}
            className="relative glass-card overflow-hidden p-6 rounded-xl cursor-default"
        >
            <motion.div style={shineStyle} />
            <div style={{ transform: "translateZ(30px)" }}>
                {children}
            </div>
        </motion.div>
    );
};
*/

import React from 'react';
import { motion, useReducedMotion } from 'framer-motion';

/**
 * Ambient, slow-moving 3D shapes scattered around the background.
 * Uses pure CSS 3D for geometry and Framer Motion for linear rotation loops.
 * 
 * @param {Object} props
 * @param {string} [props.className] - Extra classes for the container
 */
export const FloatingShapes = ({ className = '' }) => {
    const shouldReduceMotion = useReducedMotion();

    // Configuration for scattered ambient shapes matching AURA spec
    const shapes = [
        { id: 1, type: 'cube', size: 60, top: '15%', left: '10%', opacity: 0.1, duration: 12 },
        { id: 2, type: 'ring', size: 100, top: '70%', left: '80%', opacity: 0.08, duration: 15 },
        { id: 3, type: 'dodecahedron', size: 40, top: '80%', left: '15%', opacity: 0.15, duration: 9 },
        { id: 4, type: 'cube', size: 80, top: '25%', left: '75%', opacity: 0.05, duration: 14 },
        { id: 5, type: 'ring', size: 50, top: '50%', left: '40%', opacity: 0.1, duration: 10 }
    ];

    // Respect accessibility settings
    if (shouldReduceMotion) return null;

    return (
        <div
            className={`absolute inset-0 pointer-events-none overflow-hidden z-0 ${className}`}
            style={{ perspective: '800px', transformStyle: 'preserve-3d' }}
        >
            {shapes.map((shape) => (
                <motion.div
                    key={shape.id}
                    className="absolute"
                    style={{
                        top: shape.top,
                        left: shape.left,
                        width: shape.size,
                        height: shape.size,
                        opacity: shape.opacity,
                        transformStyle: 'preserve-3d',
                        willChange: 'transform'
                    }}
                    animate={{
                        rotateX: [0, 360],
                        rotateY: [0, 180],
                        y: [0, -30, 0]
                    }}
                    transition={{
                        duration: shape.duration,
                        repeat: Infinity,
                        ease: "linear"
                    }}
                >
                    {/* Render raw geometric approximations based on type directly via CSS */}
                    {shape.type === 'cube' && (
                        <div className="w-full h-full border border-white/40 bg-white/5 rounded-sm" />
                    )}
                    {shape.type === 'ring' && (
                        <div className="w-full h-full border-[4px] border-sky-400/30 rounded-full" />
                    )}
                    {shape.type === 'dodecahedron' && (
                        <div className="w-full h-full border-2 border-fuchsia-400/20 rotate-45" />
                    )}
                </motion.div>
            ))}
        </div>
    );
};

/*
USAGE EXAMPLE:
import { FloatingShapes } from './FloatingShapes';

export const HeroSection = () => {
    return (
        <section className="relative w-full min-h-screen bg-slate-900">
            <FloatingShapes />
            <div className="relative z-10 text-white">
                <h1>Content Above Shapes</h1>
            </div>
        </section>
    );
};
*/

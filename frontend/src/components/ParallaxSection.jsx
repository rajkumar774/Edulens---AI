import React, { useRef } from 'react';
import { motion, useScroll, useReducedMotion } from 'framer-motion';
import { useParallax } from '../hooks/useParallax';

/**
 * A layout wrapper orchestrating multi-depth scroll parallax 
 * with integrated 3D scroll-triggered entrance animations.
 * 
 * @param {Object} props
 * @param {string} [props.title] - Section heading text
 * @param {React.ReactNode} props.children - Main section content (cards, etc)
 * @param {React.ReactNode} [props.background] - Elements sent to the deepest background plane
 * @param {React.ReactNode} [props.midground] - Floating elements on medium parallax depth
 */
export const ParallaxSection = ({ title, children, background, midground }) => {
    const sectionRef = useRef(null);
    const shouldReduceMotion = useReducedMotion();

    const { scrollY } = useScroll({ smooth: 0.1 });

    // Abstracting to standard depth definitions from system spec:
    // depth: -3 -> 200px drift, depth: -2 -> 400px drift, depth: -1 -> 600px drift
    const bgY = useParallax(scrollY, 200);
    const midY = useParallax(scrollY, 400);
    const headY = useParallax(scrollY, 600);

    return (
        <section ref={sectionRef} className="relative w-full py-32 overflow-hidden bg-transparent">
            {/* Layer 1: Background (Depth -3) */}
            {background && (
                <motion.div
                    style={shouldReduceMotion ? {} : { y: bgY, willChange: 'transform' }}
                    className="absolute inset-0 z-0 opacity-40 pointer-events-none"
                >
                    {background}
                </motion.div>
            )}

            {/* Layer 2: Midground (Depth -2) */}
            {midground && (
                <motion.div
                    style={shouldReduceMotion ? {} : { y: midY, willChange: 'transform' }}
                    className="absolute inset-0 z-10 pointer-events-none"
                >
                    {midground}
                </motion.div>
            )}

            {/* Foreground Content Wrapper */}
            <div className="relative z-20 max-w-7xl mx-auto px-4">

                {/* Layer 3: Section heading (Depth -1) drifting slightly faster compared to content speed */}
                {title && (
                    <motion.div
                        style={shouldReduceMotion ? {} : { y: headY, willChange: 'transform' }}
                        className="mb-16"
                    >
                        {/* 3D Transform reveal for text: slicing in from side */}
                        <motion.h2
                            initial={{ opacity: 0, x: -60, rotateY: -30 }}
                            whileInView={{ opacity: 1, x: 0, rotateY: 0 }}
                            transition={{ type: "spring", stiffness: 60, damping: 20 }}
                            viewport={{ once: true, margin: "-100px" }}
                            style={{ transformPerspective: 1200 }}
                            className="text-4xl md:text-6xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-slate-400"
                        >
                            {title}
                        </motion.h2>
                    </motion.div>
                )}

                {/* Layer 4: Foreground content / Cards (Normal depth handling but pop in from bottom) */}
                <div className="relative z-30">
                    <motion.div
                        initial={shouldReduceMotion ? { opacity: 0 } : { opacity: 0, y: 80, rotateX: 45 }}
                        whileInView={shouldReduceMotion ? { opacity: 1 } : { opacity: 1, y: 0, rotateX: 0 }}
                        transition={{
                            type: "spring",
                            stiffness: 80,
                            damping: 20,
                            // Individual children stagger handled downstream in standard implementations
                            delay: 0.1
                        }}
                        viewport={{ once: true, margin: "-80px" }}
                        style={shouldReduceMotion ? {} : { transformPerspective: 1200 }}
                    >
                        {children}
                    </motion.div>
                </div>
            </div>
        </section>
    );
};

/*
USAGE EXAMPLE:
import { ParallaxSection } from './ParallaxSection';
import { FloatingShapes } from './FloatingShapes';
import { motion } from 'framer-motion';

export const EnhancedPage = () => {
    return (
        <ParallaxSection 
            title="Next-Gen Architecture"
            background={<FloatingShapes className="opacity-50" />}
            midground={<div className="absolute top-[20%] right-[10%] w-64 h-64 bg-fuchsia-500/20 blur-3xl rounded-full" />}
        >
            <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
                <motion.div>Feature</motion.div>
            </div>
        </ParallaxSection>
    );
};
*/

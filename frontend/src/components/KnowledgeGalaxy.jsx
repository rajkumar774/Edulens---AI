import { useRef, useState, useMemo } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Stars, Html, Line } from '@react-three/drei';
import * as THREE from 'three';

// ===== Color mapping by classification =====
const CLASSIFICATION_COLORS = {
    critical: '#ef4444',
    needs_work: '#f59e0b',
    stable: '#22c55e',
    mastered: '#14b8a6',
};

const CLASSIFICATION_EMISSIVE = {
    critical: '#ff0000',
    needs_work: '#ff8800',
    stable: '#00ff44',
    mastered: '#00ffcc',
};

// ===== Single Concept Node =====
function ConceptNode({ position, concept, size, color, emissive, classification, onClick, isSelected }) {
    const meshRef = useRef();
    const [hovered, setHovered] = useState(false);

    useFrame((state) => {
        if (meshRef.current) {
            // Gentle floating animation
            meshRef.current.position.y = position[1] + Math.sin(state.clock.elapsedTime * 0.5 + position[0]) * 0.15;

            // Pulse for critical nodes
            if (classification === 'critical') {
                const pulse = Math.sin(state.clock.elapsedTime * 3) * 0.15 + 1;
                meshRef.current.scale.setScalar(size * pulse);
            }
        }
    });

    return (
        <group>
            <mesh
                ref={meshRef}
                position={position}
                onClick={(e) => { e.stopPropagation(); onClick(); }}
                onPointerOver={() => setHovered(true)}
                onPointerOut={() => setHovered(false)}
            >
                <sphereGeometry args={[size, 32, 32]} />
                <meshStandardMaterial
                    color={hovered ? '#ffffff' : color}
                    emissive={emissive}
                    emissiveIntensity={hovered ? 1.5 : (classification === 'critical' ? 1 : 0.5)}
                    roughness={0.2}
                    metalness={0.8}
                    transparent
                    opacity={0.9}
                />
            </mesh>

            {/* Glow ring */}
            <mesh position={position} rotation={[Math.PI / 2, 0, 0]}>
                <ringGeometry args={[size * 1.3, size * 1.5, 32]} />
                <meshBasicMaterial color={color} transparent opacity={hovered ? 0.4 : 0.15} side={THREE.DoubleSide} />
            </mesh>

            {/* Label */}
            {(hovered || isSelected) && (
                <Html position={[position[0], position[1] + size + 0.8, position[2]]} center>
                    <div
                        className="glass-card px-4 py-3 text-center min-w-[180px] pointer-events-none"
                        style={{ transform: 'translateY(-10px)' }}
                    >
                        <p className="font-bold text-sm text-white">{concept.concept || concept.topic}</p>
                        <p className="text-xs text-slate-400 mt-1">{concept.topic}</p>
                        <div className="flex items-center justify-center gap-2 mt-2">
                            <span
                                className="text-xs font-mono font-bold px-2 py-0.5 rounded-full"
                                style={{ color, background: `${color}22`, border: `1px solid ${color}44` }}
                            >
                                {concept.score}%
                            </span>
                            <span className="text-xs text-slate-500">{classification}</span>
                        </div>
                        {concept.prerequisite_concept && (
                            <p className="text-xs text-rose-400 mt-1">
                                ⚡ Needs: {concept.prerequisite_concept}
                            </p>
                        )}
                    </div>
                </Html>
            )}
        </group>
    );
}

// ===== Prerequisite Edge Lines =====
function PrerequisiteEdge({ from, to, color }) {
    const midPoint = [
        (from[0] + to[0]) / 2,
        (from[1] + to[1]) / 2 + 0.5,
        (from[2] + to[2]) / 2,
    ];

    return (
        <Line
            points={[from, midPoint, to]}
            color={color}
            lineWidth={1.5}
            transparent
            opacity={0.4}
            dashed
            dashScale={3}
            dashSize={0.3}
            gapSize={0.2}
        />
    );
}

// ===== Galaxy Scene =====
function GalaxyScene({ concepts, onSelect, selectedId }) {
    // Position concepts in 3D space based on topic clusters
    const positioned = useMemo(() => {
        const topicGroups = {};
        concepts.forEach((c) => {
            const topic = c.topic;
            if (!topicGroups[topic]) topicGroups[topic] = [];
            topicGroups[topic].push(c);
        });

        const result = [];
        const topicKeys = Object.keys(topicGroups);
        const angleStep = (2 * Math.PI) / Math.max(topicKeys.length, 1);

        topicKeys.forEach((topic, topicIdx) => {
            const group = topicGroups[topic];
            const baseAngle = angleStep * topicIdx;
            const baseRadius = 4 + topicIdx * 0.5;

            group.forEach((concept, conceptIdx) => {
                const subAngle = baseAngle + (conceptIdx - group.length / 2) * 0.4;
                const radius = baseRadius + conceptIdx * 0.8;

                const x = Math.cos(subAngle) * radius;
                const z = Math.sin(subAngle) * radius;
                const y = (Math.random() - 0.5) * 3 + (concept.score / 100 - 0.5) * 4;

                const classification = concept.classification || 'stable';
                const size = 0.3 + (concept.frequency || 1) * 0.15;

                result.push({
                    ...concept,
                    position: [x, y, z],
                    size: Math.min(size, 0.8),
                    color: CLASSIFICATION_COLORS[classification],
                    emissive: CLASSIFICATION_EMISSIVE[classification],
                    classification,
                });
            });
        });

        return result;
    }, [concepts]);

    // Build edges from prerequisite relationships
    const edges = useMemo(() => {
        const posMap = {};
        positioned.forEach((p) => {
            posMap[p.concept || p.topic] = p.position;
        });

        return positioned
            .filter((p) => p.prerequisite_concept && posMap[p.prerequisite_concept])
            .map((p) => ({
                from: posMap[p.prerequisite_concept],
                to: p.position,
                color: CLASSIFICATION_COLORS[p.classification] || '#64748b',
            }));
    }, [positioned]);

    return (
        <>
            {/* Ambient & Lights */}
            <ambientLight intensity={0.3} />
            <pointLight position={[10, 10, 10]} intensity={0.8} color="#0ea5e9" />
            <pointLight position={[-10, -5, -10]} intensity={0.5} color="#8b5cf6" />
            <pointLight position={[0, 10, -5]} intensity={0.3} color="#14b8a6" />

            {/* Starfield Background */}
            <Stars radius={50} depth={80} count={3000} factor={3} saturation={0.5} fade speed={0.5} />

            {/* Prerequisite Edges */}
            {edges.map((edge, i) => (
                <PrerequisiteEdge key={`edge-${i}`} {...edge} />
            ))}

            {/* Concept Nodes */}
            {positioned.map((node, i) => (
                <ConceptNode
                    key={`node-${i}`}
                    position={node.position}
                    concept={node}
                    size={node.size}
                    color={node.color}
                    emissive={node.emissive}
                    classification={node.classification}
                    isSelected={selectedId === (node.concept || node.topic)}
                    onClick={() => onSelect(node)}
                />
            ))}

            {/* Controls */}
            <OrbitControls
                enablePan={true}
                enableZoom={true}
                enableRotate={true}
                autoRotate={true}
                autoRotateSpeed={0.3}
                maxDistance={25}
                minDistance={3}
            />
        </>
    );
}

// ===== Main Knowledge Galaxy Component =====
export default function KnowledgeGalaxy({ concepts = [], onSelectConcept }) {
    const [selected, setSelected] = useState(null);

    const handleSelect = (node) => {
        setSelected(node.concept || node.topic);
        if (onSelectConcept) onSelectConcept(node);
    };

    if (concepts.length === 0) {
        return (
            <div className="glass-card p-12 text-center">
                <span className="text-6xl block mb-4">🌌</span>
                <p className="text-slate-400">Upload test results to see your Knowledge Galaxy</p>
            </div>
        );
    }

    return (
        <div className="relative w-full" style={{ height: '500px' }}>
            {/* Legend */}
            <div className="absolute top-4 left-4 z-10 glass-card px-4 py-3">
                <p className="text-xs font-semibold text-slate-300 mb-2">MASTERY LEGEND</p>
                <div className="flex flex-wrap gap-3">
                    {[
                        { label: 'Mastered', color: '#14b8a6' },
                        { label: 'Stable', color: '#22c55e' },
                        { label: 'Needs Work', color: '#f59e0b' },
                        { label: 'Critical', color: '#ef4444' },
                    ].map((l) => (
                        <span key={l.label} className="flex items-center gap-1.5 text-xs text-slate-400">
                            <span className="w-2.5 h-2.5 rounded-full" style={{ background: l.color }} />
                            {l.label}
                        </span>
                    ))}
                </div>
            </div>

            {/* Instructions */}
            <div className="absolute bottom-4 right-4 z-10 glass-card px-4 py-2">
                <p className="text-xs text-slate-500">🖱️ Drag to orbit · Scroll to zoom · Click node for details</p>
            </div>

            {/* Three.js Canvas */}
            <Canvas
                camera={{ position: [8, 5, 8], fov: 60 }}
                className="galaxy-canvas"
                style={{ background: 'radial-gradient(ellipse at center, #0f172a 0%, #020617 100%)' }}
            >
                <GalaxyScene concepts={concepts} onSelect={handleSelect} selectedId={selected} />
            </Canvas>
        </div>
    );
}

import type { Transition, Variants } from 'framer-motion'

/** Page entry: fade + rise, 0.4s ease. */
export const pageTransition: Transition = { duration: 0.4, ease: 'easeOut' }

export const pageVariants: Variants = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0, transition: pageTransition },
}

/** Parent that staggers its GlassCard children by 0.08s. */
export const staggerContainer: Variants = {
  initial: {},
  animate: { transition: { staggerChildren: 0.08 } },
}

export const cardItem: Variants = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0, transition: pageTransition },
}

/** Button press feedback. */
export const tapScale = { scale: 0.97 }

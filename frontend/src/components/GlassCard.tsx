import { motion } from 'framer-motion'
import type { HTMLMotionProps } from 'framer-motion'
import { cardItem } from '../lib/motion'

type GlassCardProps = HTMLMotionProps<'div'> & {
  /** Lift + violet glow on hover. */
  hover?: boolean
  /** Rose border for destructive sections. */
  danger?: boolean
}

/**
 * Glassmorphism card. Uses the shared `cardItem` variants, so inside a
 * `staggerContainer` parent the cards animate in 0.08s apart.
 */
export default function GlassCard({ hover = false, danger = false, className = '', children, ...rest }: GlassCardProps) {
  const classes = ['glass-card', hover && 'glass-card--hover', danger && 'glass-card--danger', className]
    .filter(Boolean)
    .join(' ')

  return (
    <motion.div variants={cardItem} className={classes} {...rest}>
      {children}
    </motion.div>
  )
}

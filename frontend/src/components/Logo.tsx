/** Wireframe-gem brand mark, echoing the hero icosahedron. */
export default function Logo({ withText = true }: { withText?: boolean }) {
  return (
    <span className="brand">
      <svg className="brand__mark" viewBox="0 0 32 32" fill="none" aria-hidden="true">
        <path d="M16 2 29 9.5v13L16 30 3 22.5v-13L16 2Z" stroke="#7C3AED" strokeWidth="1.8" strokeLinejoin="round" />
        <path d="M16 2v28M3 9.5l26 13M29 9.5l-26 13" stroke="#7C3AED" strokeOpacity="0.55" strokeWidth="1.2" />
        <circle cx="16" cy="16" r="2.6" fill="#F59E0B" />
      </svg>
      {withText && <span>Prepwise Intel</span>}
    </span>
  )
}

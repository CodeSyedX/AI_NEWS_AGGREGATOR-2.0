/** Atmospheric CSS-only aurora: three drifting blurred gradients at 0.15 opacity. */
export default function AuroraBackground() {
  return (
    <div className="aurora" aria-hidden="true">
      <div className="aurora__blob aurora__blob--violet" />
      <div className="aurora__blob aurora__blob--indigo" />
      <div className="aurora__blob aurora__blob--amber" />
    </div>
  )
}

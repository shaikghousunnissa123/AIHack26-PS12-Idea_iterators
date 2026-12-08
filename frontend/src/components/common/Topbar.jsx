export default function Topbar({ title, subtitle, rightContent }) {
  return (
    <header className="topbar">
      <div>
        <h1 className="topbar-title">{title}</h1>
        {subtitle && <p className="topbar-sub">{subtitle}</p>}
      </div>
      {rightContent && <div className="topbar-right">{rightContent}</div>}
    </header>
  )
}

// Searchable combobox (typeahead) backed by an async fetcher.
//
// Props:
//   value        – currently selected value (or "")
//   label        – display text for the current value (shown when not editing)
//   placeholder
//   fetchOptions(query) -> Promise<[{ value, label, disabled? }]>
//   onChange(option | null)  – called with the chosen option (or null when cleared)
import { useEffect, useRef, useState } from "react";

export default function SearchSelect({ value, label = "", placeholder, fetchOptions, onChange }) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [options, setOptions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [active, setActive] = useState(0);
  const boxRef = useRef(null);

  // Close when clicking outside.
  useEffect(() => {
    function onDocClick(e) {
      if (boxRef.current && !boxRef.current.contains(e.target)) setOpen(false);
    }
    document.addEventListener("mousedown", onDocClick);
    return () => document.removeEventListener("mousedown", onDocClick);
  }, []);

  // Debounced fetch while the dropdown is open.
  useEffect(() => {
    if (!open) return;
    let alive = true;
    setLoading(true);
    const t = setTimeout(() => {
      fetchOptions(query)
        .then((opts) => { if (alive) { setOptions(opts); setActive(0); } })
        .catch(() => { if (alive) setOptions([]); })
        .finally(() => { if (alive) setLoading(false); });
    }, 200);
    return () => { alive = false; clearTimeout(t); };
  }, [open, query, fetchOptions]);

  function choose(opt) {
    if (opt.disabled) return;
    onChange(opt);
    setOpen(false);
    setQuery("");
  }

  function onKeyDown(e) {
    if (!open && (e.key === "ArrowDown" || e.key === "Enter")) { setOpen(true); return; }
    if (e.key === "ArrowDown") { e.preventDefault(); setActive((a) => Math.min(a + 1, options.length - 1)); }
    else if (e.key === "ArrowUp") { e.preventDefault(); setActive((a) => Math.max(a - 1, 0)); }
    else if (e.key === "Enter" && options[active]) { e.preventDefault(); choose(options[active]); }
    else if (e.key === "Escape") setOpen(false);
  }

  const displayText = open ? query : label;

  return (
    <div className="search-select" ref={boxRef}>
      <input
        type="text"
        value={displayText}
        placeholder={value && !open ? label : placeholder}
        autoComplete="off"
        onFocus={() => setOpen(true)}
        onChange={(e) => { setQuery(e.target.value); if (!open) setOpen(true); }}
        onKeyDown={onKeyDown}
      />
      {value && !open && (
        <button type="button" className="ss-clear" title="Clear"
          onMouseDown={(e) => { e.preventDefault(); onChange(null); }}>×</button>
      )}
      {open && (
        <ul className="ss-list">
          {loading && <li className="ss-empty">Searching…</li>}
          {!loading && options.length === 0 && <li className="ss-empty">No matches</li>}
          {!loading && options.map((opt, i) => (
            <li
              key={opt.value}
              className={`ss-opt ${i === active ? "active" : ""} ${opt.disabled ? "disabled" : ""}`}
              onMouseEnter={() => setActive(i)}
              onMouseDown={(e) => { e.preventDefault(); choose(opt); }}
            >
              {opt.label}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

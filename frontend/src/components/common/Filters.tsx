export function Filters({ fields, values, set }: { fields: Record<string, string | [string, string][]>, values: Record<string, string>, set: (v: Record<string, string>) => void }) {
  return <div className="filters">{Object.entries(fields).map(([name, options]) => {
    const props = { value: values[name] || "", onChange: (e: { target: { value: string } }) => set({ ...values, [name]: e.target.value }) }
    return <label key={name}>{name}{typeof options === "string" ? <input type={options} {...props} /> : <select {...props}>
      <option value="">Tutti</option>{options.map(([id, text]) => <option key={id} value={id}>{text}</option>)}</select>}</label>
  })}
    <button className="light" onClick={() => set({})}>Azzera</button>
  </div>
}

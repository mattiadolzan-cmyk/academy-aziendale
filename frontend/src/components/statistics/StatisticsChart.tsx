import { BarChart, Bar, CartesianGrid, ResponsiveContainer, XAxis, YAxis, Tooltip, Legend } from "recharts"
import { type Group } from "../../types/models"

export function StatisticsChart({ groups }: { groups: Group[] }) {
  return <ResponsiveContainer width="100%" height={280}>
          <BarChart data={groups.map(g => ({ ...g, label: g.mese + " · " + g.categoria }))}>
            <CartesianGrid vertical={false} stroke="#edf1f8" />
            <XAxis dataKey="label" fontSize={11} />
            <YAxis allowDecimals={false} width={34} />
            <Tooltip />
            <Legend />
            <Bar name="Assegnazioni" dataKey="numeroAssegnazioni" fill="#2563eb" radius={[4, 4, 0, 0]} />
            <Bar name="Completamenti" dataKey="numeroCompletamenti" fill="#059669" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
}

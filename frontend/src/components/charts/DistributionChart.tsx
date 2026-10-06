import { Box, Typography } from '@mui/material'
import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts'
import { riskColor, socColors } from '../../theme/tokens'
import { DistributionItem } from '../../api/dashboard'

export function DistributionChart({
  title,
  data,
  colorFor,
}: {
  title: string
  data: DistributionItem[]
  colorFor?: (name: string) => string
}) {
  const palette = ['#4F8CFF', '#35C2D8', '#F2C94C', '#F2994A', '#FF5D6C', '#8B7CFF']
  return (
    <Box>
      <Typography variant="subtitle1" fontWeight={700} sx={{ mb: 1 }}>
        {title}
      </Typography>
      <Box sx={{ height: 240, minWidth: 0 }}>
        <ResponsiveContainer width="100%" height={240}>
          <PieChart>
            <Pie data={data} dataKey="count" nameKey="name" innerRadius={58} outerRadius={88} paddingAngle={2}>
              {data.map((entry, index) => (
                <Cell
                  key={entry.name}
                  fill={colorFor ? colorFor(entry.name) : palette[index % palette.length]}
                />
              ))}
            </Pie>
            <Tooltip
              contentStyle={{
                background: socColors.elevated,
                border: `1px solid ${socColors.border}`,
              }}
            />
          </PieChart>
        </ResponsiveContainer>
      </Box>
      {data.map((item) => (
        <Typography key={item.name} variant="body2" color="text.secondary">
          {item.name}: {item.count}
        </Typography>
      ))}
    </Box>
  )
}

export function riskDistributionColor(name: string) {
  return riskColor(name)
}

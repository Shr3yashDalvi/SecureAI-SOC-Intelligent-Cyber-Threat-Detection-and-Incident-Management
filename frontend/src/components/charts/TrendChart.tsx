import { Box, Typography } from '@mui/material'
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { ActivityTrendItem } from '../../api/dashboard'
import { brand, socColors } from '../../theme/tokens'

export function TrendChart({ data }: { data: ActivityTrendItem[] }) {
  return (
    <Box>
      <Typography variant="subtitle1" fontWeight={700} sx={{ mb: 1 }}>
        Security activity (7 days)
      </Typography>
      <Box sx={{ height: 240, minWidth: 0 }}>
        <ResponsiveContainer width="100%" height={240}>
          <AreaChart data={data}>
            <CartesianGrid stroke={socColors.border} strokeDasharray="3 3" />
            <XAxis dataKey="date" stroke={socColors.muted} fontSize={11} />
            <YAxis stroke={socColors.muted} fontSize={11} allowDecimals={false} />
            <Tooltip
              contentStyle={{
                background: socColors.elevated,
                border: `1px solid ${socColors.border}`,
              }}
            />
            <Area type="monotone" dataKey="event_count" stroke={brand.blue} fill={`${brand.blue}33`} name="Events" />
            <Area
              type="monotone"
              dataKey="high_risk_count"
              stroke="#FF5D6C"
              fill="#FF5D6C22"
              name="High / Critical"
            />
          </AreaChart>
        </ResponsiveContainer>
      </Box>
    </Box>
  )
}

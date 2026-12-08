export const DEMO_OVERVIEW = {
  currentConsumption: 1250,
  todayCost: 12500,
  potentialSavings: 2000,
  co2Emissions: 875,
  trend: [
    { label: '9 AM', actual: 940, predicted: 920 },
    { label: '12 PM', actual: 1080, predicted: 1050 },
    { label: '3 PM', actual: 1210, predicted: 1180 },
    { label: '6 PM', actual: 1250, predicted: 1290 },
    { label: '9 PM', actual: 1140, predicted: 1160 },
    { label: '12 AM', actual: 890, predicted: 910 },
  ],
  alerts: [
    { severity: 'high', title: 'High', description: 'Unusual spike detected', time: 'Today, 04:12 PM' },
    { severity: 'medium', title: 'Medium', description: 'Higher consumption than baseline', time: 'Today, 11:15 AM' },
    { severity: 'info', title: 'Info', description: 'Load shifted to off-peak hours', time: 'Today, 09:30 AM' },
  ],
}

export const DEMO_MONITORING = {
  totalUsage: 78450,
  totalCost: 62750,
  peakUsage: 1520,
  hourly: [
    { label: 'Mon', actual: 920 },
    { label: 'Tue', actual: 1040 },
    { label: 'Wed', actual: 1120 },
    { label: 'Thu', actual: 1090 },
    { label: 'Fri', actual: 1260 },
    { label: 'Sat', actual: 1380 },
    { label: 'Sun', actual: 1180 },
  ],
  daily: [
    { label: 'Day 1', actual: 11200 },
    { label: 'Day 2', actual: 11850 },
    { label: 'Day 3', actual: 10900 },
    { label: 'Day 4', actual: 12400 },
    { label: 'Day 5', actual: 13100 },
    { label: 'Day 6', actual: 9800 },
    { label: 'Day 7', actual: 9200 },
  ],
  monthly: [
    { label: 'Jan', actual: 312000 },
    { label: 'Feb', actual: 298000 },
    { label: 'Mar', actual: 325000 },
    { label: 'Apr', actual: 318000 },
  ],
  machines: [
    { name: 'Furnace', value: 45, color: '#0ea5e9' },
    { name: 'Rolling Mill', value: 35, color: '#8b5cf6' },
    { name: 'Others', value: 20, color: '#10b981' },
  ],
}

export const DEMO_FORECAST = {
  series: [
    { label: '9 AM', actual: 950, predicted: 930 },
    { label: '12 PM', actual: 1100, predicted: 1085 },
    { label: '3 PM', actual: 1250, predicted: 1220 },
    { label: '6 PM', actual: 1210, predicted: 1260 },
    { label: '9 PM', actual: 1150, predicted: 1190 },
    { label: '12 AM', actual: null, predicted: 1020 },
  ],
  nextHour: 1280,
  nextDay: 12450,
  mape: 4.8,
  processingText: 'Forecast generated in 0.32 sec',
}

export const DEMO_ANOMALIES = {
  total: 5,
  highSeverity: 2,
  precision: 94.1,
  series: [
    { label: 'Mon', actual: 920, isAnomaly: false },
    { label: 'Tue', actual: 980, isAnomaly: false },
    { label: 'Wed', actual: 1450, isAnomaly: true },
    { label: 'Thu', actual: 1010, isAnomaly: false },
    { label: 'Fri', actual: 1320, isAnomaly: true },
    { label: 'Sat', actual: 960, isAnomaly: false },
    { label: 'Sun', actual: 940, isAnomaly: false },
  ],
  latestHighlight: {
    title: 'Unusual Spike Detected',
    time: 'Today, 04:12 PM',
    expected: 980,
    actual: 1450,
    reason: 'Consumption exceeded expected hourly baseline.',
  },
  history: [
    { timestamp: 'Apr 30, 04:12 PM', type: 'Spike', severity: 'High', status: 'Investigated', actual: 1450, expected: 980 },
    { timestamp: 'Apr 29, 11:15 AM', type: 'Idle Spike', severity: 'Medium', status: 'Open', actual: 620, expected: 390 },
    { timestamp: 'Apr 28, 02:30 AM', type: 'Drop', severity: 'Low', status: 'Resolved', actual: 180, expected: 410 },
  ],
}

export const DEMO_OPTIMISATION = {
  peakRate: 12,
  normalRate: 8,
  offPeakRate: 5,
  shiftedKwh: 100,
  originalCost: 1900,
  optimisedCost: 1200,
  estimatedSavings: 700,
}

export const DEMO_SAVINGS = {
  monthlySavings: 10000,
  energySaved: 1250,
  co2Reduced: 875,
  costTrend: [
    { label: 'Week 1', before: 18000, after: 15500 },
    { label: 'Week 2', before: 17500, after: 14200 },
    { label: 'Week 3', before: 16900, after: 12900 },
    { label: 'Week 4', before: 16400, after: 11800 },
  ],
  beforeCo2: 4375,
  afterCo2: 3500,
}

export const DEMO_DATA_INFO = {
  fileName: 'Steel_industry_data.csv',
  records: 35040,
  dateRange: '2018-01-01 to 2018-12-31',
  status: 'Valid',
  missingValues: 0,
  duplicateRows: 0,
  preview: [
    { date: '2018-01-01 00:15', Usage_kWh: 3.17, Load_Type: 'Light_Load', WeekStatus: 'Weekday' },
    { date: '2018-01-01 00:30', Usage_kWh: 4.00, Load_Type: 'Light_Load', WeekStatus: 'Weekday' },
    { date: '2018-01-01 00:45', Usage_kWh: 3.24, Load_Type: 'Light_Load', WeekStatus: 'Weekday' },
    { date: '2018-01-01 01:00', Usage_kWh: 3.31, Load_Type: 'Light_Load', WeekStatus: 'Weekday' },
  ],
}

export const DEMO_SETTINGS = {
  peakTariff: 12,
  normalTariff: 8,
  offPeakTariff: 5,
  peakTime: '18:00 - 22:00',
  allowedShiftingHours: '22:00 - 06:00',
  maxShiftableKwh: 500,
  forecastRefreshInterval: '1 hour',
  anomalySensitivity: 'Medium',
  emissionFactor: 0.82,
}

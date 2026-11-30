import { request } from './http'

export const listAttractions = () => request('/attractions')
export const getAttractionAvailability = ({ startDate, endDate, ids = [] }) => {
  const params = new URLSearchParams({ start_date: startDate, end_date: endDate })
  if (ids.length) params.set('ids', ids.join(','))
  return request(`/attractions/availability?${params.toString()}`)
}

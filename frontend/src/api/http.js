import axios from 'axios'

const http = axios.create({
  baseURL: 'http://localhost:5002',
  timeout: 8000,
})

export default http
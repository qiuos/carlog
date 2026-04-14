import 'vuetify/styles'
import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'
import '@mdi/font/css/materialdesignicons.css'

const vuetify = createVuetify({
  components,
  directives,
  theme: {
    defaultTheme: 'light',
    themes: {
      light: {
        colors: {
          primary: '#000000',
          secondary: '#666666',
          accent: '#000000',
          error: '#ee0000',
          success: '#0070f3',
          warning: '#f5a623',
          background: '#ffffff',
          surface: '#ffffff',
        },
      },
    },
  },
  defaults: {
    VCard: {
      flat: true,
    },
    VBtn: {
      flat: true,
    },
  },
})

export default vuetify
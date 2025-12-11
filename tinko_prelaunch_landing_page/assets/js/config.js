window.tailwind = {
    config: {
        theme: {
            extend: {
                fontFamily: {
                    sans: ['Inter', 'sans-serif'],
                    mono: ['JetBrains Mono', 'monospace'],
                },
                colors: {
                    brand: {
                        50: '#f0f9ff',
                        100: '#e0f2fe',
                        500: '#0ea5e9',
                        600: '#0284c7',
                        900: '#0c4a6e',
                        dark: '#0B1120'
                    }
                },
                boxShadow: {
                    'glow': '0 0 40px -10px rgba(14, 165, 233, 0.3)',
                },
                animation: {
                    'fade-in-up': 'fadeInUp 0.8s ease-out forwards',
                    'width-pulse': 'widthPulse 2s ease-in-out infinite',
                },
                keyframes: {
                    fadeInUp: {
                        '0%': { opacity: '0', transform: 'translateY(20px)' },
                        '100%': { opacity: '1', transform: 'translateY(0)' },
                    },
                    widthPulse: {
                        '0%, 100%': { width: '60%' },
                        '50%': { width: '80%' },
                    }
                }
            }
        }
    }
}

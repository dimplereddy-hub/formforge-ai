module.exports = {
  testEnvironment: 'node',
  transform: {},
  collectCoverageFrom: ['src/services/api.js'],
  coverageDirectory: 'coverage',
  coverageReporters: ['text', 'lcov'],
  coverageThreshold: {
    global: {
      branches: 60,
      functions: 60,
      lines: 60,
      statements: 60,
    },
  },
};

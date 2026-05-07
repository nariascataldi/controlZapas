require('dotenv').config();

const dbProvider = process.env.DB_PROVIDER || 'supabase';
const databaseUrl = dbProvider === 'local' 
  ? process.env.DATABASE_URL_LOCAL || process.env.DATABASE_URL
  : process.env.DATABASE_URL;

const clientMapping = {
  supabase: '@prisma/client-supabase',
  local: '@prisma/client-local',
};

const clientPath = clientMapping[dbProvider] || clientMapping.supabase;

let PrismaClient;
try {
  PrismaClient = require(clientPath);
} catch (e) {
  console.error(`[Database] ❌ Failed to load ${clientPath}. Run: npm run db:generate (or npm run db:generate:local)`);
  PrismaClient = { PrismaClient: class {} };
}

if (!databaseUrl) {
  console.error('[Database] ❌ ERROR: DATABASE_URL is not set!');
  console.error('[Database] Please configure environment variables');
  const dummyClient = {
    $queryRaw: async () => {
      throw new Error('DATABASE_URL is not configured. Please set environment variables.');
    },
    $connect: async () => {
      throw new Error('DATABASE_URL is not configured. Please set environment variables.');
    },
    $disconnect: async () => {},
    usuario: null,
    producto: null,
    venta: null,
    cliente: null,
    variante: null,
    ventaDetalle: null,
    productoImagen: null,
  };
  module.exports = dummyClient;
  return;
}

let prisma;

try {
  prisma = new PrismaClient.PrismaClient({
    log: process.env.NODE_ENV === 'development' ? ['error', 'warn'] : ['error'],
  });
  
  if (process.env.NODE_ENV !== 'test') {
    console.log(`[Database] ✓ PrismaClient initialized (${dbProvider.toUpperCase()})`);
  }
} catch (error) {
  console.error('[Database] ❌ Failed to initialize PrismaClient:', error.message);
  prisma = {
    $queryRaw: async () => {
      throw new Error(`Database connection failed: ${error.message}`);
    },
    $connect: async () => {
      throw new Error(`Database connection failed: ${error.message}`);
    },
    $disconnect: async () => {},
    usuario: null,
    producto: null,
    venta: null,
    cliente: null,
    variante: null,
    ventaDetalle: null,
    productoImagen: null,
  };
}

module.exports = prisma;
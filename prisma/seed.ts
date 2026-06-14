import { PrismaClient } from "@prisma/client";

const prisma = new PrismaClient();

async function main() {
  await prisma.endpointConfig.upsert({
    where: { name: "default" },
    update: {},
    create: {
      name: "default",
      endpointPhMin: 6.8,
      endpointPhMax: 7.2,
      approachingPhMin: 6.0,
      approachingPhMax: 8.0,
      overTitratedPh: 8.5,
      underTitratedPh: 5.5,
      isActive: true,
    },
  });

  console.log("Seed completed: default endpoint config created.");
}

main()
  .catch((e) => {
    console.error(e);
    process.exit(1);
  })
  .finally(async () => {
    await prisma.$disconnect();
  });

const express = require('express');
const app = express();

app.get('/', (req, res) => {
  res.send("Bot działa!");
});

app.listen(3000, () => {
  console.log("Web server działa");
});

const { Client, GatewayIntentBits, REST, Routes, SlashCommandBuilder, EmbedBuilder } = require('discord.js');

const client = new Client({
  intents: [
    GatewayIntentBits.Guilds,
    GatewayIntentBits.GuildMessages,
    GatewayIntentBits.MessageContent
  ]
});

// 🔥 ID KANAŁU TRACKING
const TRACK_CHANNEL_ID = "1487457270580121710";

// 🔥 KOMENDA
const commands = [
  new SlashCommandBuilder()
    .setName('tracking')
    .setDescription('Sprawdź status paczki')
    .addStringOption(option =>
      option.setName('tracking_number')
        .setDescription('Wpisz numer przesyłki')
        .setRequired(true))
].map(cmd => cmd.toJSON());

client.once('ready', async () => {
  console.log(`Bot działa jako ${client.user.tag}`);

  const rest = new REST({ version: '10' }).setToken(process.env.TOKEN);

  try {
    await rest.put(
      Routes.applicationCommands(client.user.id),
      { body: commands }
    );
    console.log("✅ Komenda /tracking dodana");
  } catch (err) {
    console.error(err);
  }
});

// 🔥 KOMENDA TRACKING
client.on('interactionCreate', async interaction => {
  if (!interaction.isChatInputCommand()) return;

  if (interaction.commandName === 'tracking') {
    const number = interaction.options.getString('tracking_number');

    const trackingUrl = `https://t.17track.net/en#nums=${number}`;

    const embed = new EmbedBuilder()
      .setTitle("📦 Tracking paczki")
      .setDescription(
        `Kliknij poniżej aby zobaczyć status 👇\n\n👉 [Sprawdź paczkę](${trackingUrl})`
      )
      .addFields(
        { name: "📦 Numer przesyłki", value: number }
      )
      .setColor(0x00bfff)
      .setFooter({ text: "NestTracking 🔥" });

    await interaction.reply({
      embeds: [embed],
      ephemeral: true
    });
  }
});

// 🔥 USUWANIE WIADOMOŚCI (TYLKO TEN KANAŁ)
client.on('messageCreate', async (message) => {
  if (message.author.bot) return;

  // tylko na kanale tracking
  if (message.channel.id !== TRACK_CHANNEL_ID) return;

  // nie ruszaj komend
  if (message.content.startsWith("/")) return;

  try {
    await message.delete();
  } catch (err) {
    console.log("Nie mogę usunąć wiadomości");
  }
});

client.login(process.env.TOKEN);
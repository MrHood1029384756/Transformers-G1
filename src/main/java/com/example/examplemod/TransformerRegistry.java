package com.example.examplemod;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.neoforged.neoforge.common.DeferredSpawnEggItem;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;

public final class TransformerRegistry {
    public static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(TransformersG1Mod.MODID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(TransformersG1Mod.MODID);
    public static final DeferredRegister<EntityType<?>> ENTITIES =
            DeferredRegister.create(Registries.ENTITY_TYPE, TransformersG1Mod.MODID);
    public static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES =
            DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, TransformersG1Mod.MODID);
    public static final DeferredRegister<SoundEvent> SOUNDS =
            DeferredRegister.create(Registries.SOUND_EVENT, TransformersG1Mod.MODID);
    public static final DeferredRegister<CreativeModeTab> TABS =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, TransformersG1Mod.MODID);

    public static final Map<String, TransformerData> TRANSFORMERS = new LinkedHashMap<>();

    public static final List<String> MUSIC_TRACKS = List.of(
            "soundwave_theme",
            "decepticon_march",
            "autobot_harmony",
            "the_touch",
            "g1_intro");

    public static final DeferredHolder<SoundEvent, SoundEvent> RATCHET_TRANSFORM_SOUND =
            registerSound("entity.ratchet.transform");
    public static final DeferredHolder<SoundEvent, SoundEvent> ENERGON_PICKUP_SOUND =
            registerSound("item.energon.pickup");
    public static final DeferredHolder<SoundEvent, SoundEvent> MUSIC_SOUNDWAVE_THEME =
            registerSound("music.soundwave_theme");
    public static final DeferredHolder<SoundEvent, SoundEvent> MUSIC_DECEPTICON_MARCH =
            registerSound("music.decepticon_march");
    public static final DeferredHolder<SoundEvent, SoundEvent> MUSIC_AUTOBOT_HARMONY =
            registerSound("music.autobot_harmony");
    public static final DeferredHolder<SoundEvent, SoundEvent> MUSIC_THE_TOUCH =
            registerSound("music.the_touch");
    public static final DeferredHolder<SoundEvent, SoundEvent> MUSIC_G1_INTRO =
            registerSound("music.g1_intro");

    public static final Map<String, Supplier<SoundEvent>> MUSIC = musicTracks();

    public static final net.minecraft.tags.TagKey<net.minecraft.world.item.Item> GEM_TAG =
            net.minecraft.tags.TagKey.create(net.minecraft.core.registries.Registries.ITEM,
                    net.minecraft.resources.ResourceLocation.fromNamespaceAndPath("c", "gems"));

    public static final net.minecraft.tags.TagKey<net.minecraft.world.item.Item> CYBERTRONIAN_WEAPON_TAG =
            net.minecraft.tags.TagKey.create(net.minecraft.core.registries.Registries.ITEM,
                    TransformersG1Mod.id("cybertronian_weapon"));

    public static final net.minecraft.tags.TagKey<net.minecraft.world.entity.EntityType<?>> CYBERTRONIAN_PROJECTILE_TAG =
            net.minecraft.tags.TagKey.create(net.minecraft.core.registries.Registries.ENTITY_TYPE,
                    TransformersG1Mod.id("cybertronian_projectile"));

    public static final TransformerData RATCHET = registerTransformer(
            TransformerData.of("ratchet", 0.875F, 6.1F, 5.5F, 3.0F, () -> RATCHET_TRANSFORM_SOUND.get(),
                    CombatStats.LIGHT));

    public static final TransformerData OPTIMUS = registerTransformer(
            TransformerData.of("optimus_prime", 2.4F, 8.5F, 2.6F, 2.8F, () -> RATCHET_TRANSFORM_SOUND.get(),
                    CombatStats.HEAVY));

    public static final TransformerData MEGATRON = registerTransformer(
            TransformerData.of("megatron", 2.5F, 9.0F, 2.8F, 2.2F, () -> RATCHET_TRANSFORM_SOUND.get(),
                    CombatStats.HEAVY));
    public static final TransformerData SOUNDWAVE = registerTransformer(
            TransformerData.of("soundwave", 2.2F, 7.5F, 0.55F, 0.42F, () -> RATCHET_TRANSFORM_SOUND.get(),
                    CombatStats.LIGHT));

    public static final DeferredHolder<EntityType<?>, EntityType<RatchetEntity>> RATCHET_ENTITY =
            ENTITIES.register("ratchet", () -> EntityType.Builder
                    .of(RatchetEntity::new, MobCategory.CREATURE)
                    .sized(RATCHET.robotWidth(), RATCHET.robotHeight())
                    .clientTrackingRange(10)
                    .build("ratchet"));

    public static final DeferredItem<DeferredSpawnEggItem> RATCHET_SPAWN_EGG =
            ITEMS.register("ratchet_spawn_egg", () -> new DeferredSpawnEggItem(
                    RATCHET_ENTITY, 0xEEF2F8, 0xD4262C, new Item.Properties()));

    public static final DeferredItem<EnergonCubeItem> ENERGON_RATION =
            ITEMS.register("energon_ration", () -> new EnergonCubeItem(new Item.Properties().stacksTo(16)));

    public static final DeferredItem<BlasterItem> ION_BLASTER =
            ITEMS.register("ion_blaster", () -> new BlasterItem(new Item.Properties().stacksTo(1)
                    .rarity(net.minecraft.world.item.Rarity.EPIC), "ion_blaster"));
    public static final DeferredItem<BlasterItem> RATCHET_BLASTER =
            ITEMS.register("ratchet_blaster", () -> new BlasterItem(new Item.Properties().stacksTo(1)
                    .rarity(net.minecraft.world.item.Rarity.EPIC), "ratchet_blaster"));
    public static final DeferredItem<BlasterItem> SOUNDWAVE_BLASTER =
            ITEMS.register("soundwave_blaster", () -> new BlasterItem(new Item.Properties().stacksTo(1)
                    .rarity(net.minecraft.world.item.Rarity.EPIC), "soundwave_blaster"));

    public static final DeferredItem<MatrixOfLeadershipItem> MATRIX_OF_LEADERSHIP =
            ITEMS.register("matrix_of_leadership", () -> new MatrixOfLeadershipItem(
                    new Item.Properties().stacksTo(1).rarity(net.minecraft.world.item.Rarity.EPIC)));

    public static final DeferredItem<EnergonSolderingIronItem> ENERGON_SOLDERING_IRON =
            ITEMS.register("energon_soldering_iron", () -> new EnergonSolderingIronItem(
                    new Item.Properties().stacksTo(1)));

    public static final DeferredHolder<EntityType<?>, EntityType<LaserBoltEntity>> LASER_BOLT =
            ENTITIES.register("laser_bolt", () -> EntityType.Builder
                    .<LaserBoltEntity>of(LaserBoltEntity::new, MobCategory.MISC)
                    .sized(0.25F, 0.25F)
                    .clientTrackingRange(4)
                    .updateInterval(10)
                    .build("laser_bolt"));

    public static final DeferredHolder<EntityType<?>, EntityType<MedStationEntity>> MED_STATION =
            ENTITIES.register("med_station", () -> EntityType.Builder
                    .<MedStationEntity>of(MedStationEntity::new, MobCategory.MISC)
                    .sized(1.3F, 2.0F)
                    .clientTrackingRange(10)
                    .updateInterval(20)
                    .build("med_station"));

    public static final DeferredHolder<SoundEvent, SoundEvent> LASER_SHOOT_SOUND =
            registerSound("entity.laser.shoot");

    public static Item blasterFor(String transformer) {
        return switch (transformer) {
            case "optimus_prime" -> ION_BLASTER.get();
            case "ratchet" -> RATCHET_BLASTER.get();
            case "soundwave" -> SOUNDWAVE_BLASTER.get();
            default -> null;
        };
    }

    public static boolean hasBlaster(String transformer) {
        return blasterFor(transformer) != null;
    }

    public static float fpArmScale(String transformer) {
        return switch (transformer) {
            case "optimus_prime" -> 0.4F;
            case "megatron" -> 0.5F;
            case "soundwave" -> 0.444F;
            default -> 0.558F;
        };
    }

    public static boolean hasBuiltInGun(String transformer) {
        return "megatron".equals(transformer);
    }

    public static boolean hasTwoHandedWeapon(String transformer) {
        return "optimus_prime".equals(transformer);
    }

    public static boolean isAutobot(String transformer) {
        return "optimus_prime".equals(transformer) || "ratchet".equals(transformer);
    }

    public static boolean isMegatron(String transformer) {
        return "megatron".equals(transformer);
    }

    public static boolean isOptimus(String transformer) {
        return "optimus_prime".equals(transformer);
    }

    public static float playerEyeHeight(String transformer, int form) {
        return dataFloat(transformer, form == 1 ? "vehicleEyeHeight" : "robotEyeHeight",
                fallbackEye(transformer, form));
    }

    private static float fallbackEye(String transformer, int form) {
        if (isMegatron(transformer)) {
            return form == 1 ? 1.7F : 8.4F;
        }
        if (isSoundwave(transformer)) {
            return form == 1 ? 0.32F : 7.0F;
        }
        if ("ratchet".equals(transformer)) {
            return form == 1 ? 2.5F : 5.6F;
        }
        return form == 1 ? 2.1F : 7.9F;
    }

    private static final java.util.Map<String, com.google.gson.JsonObject> TRANSFORMER_DATA = loadData();

    private static java.util.Map<String, com.google.gson.JsonObject> loadData() {
        java.util.Map<String, com.google.gson.JsonObject> map = new java.util.HashMap<>();
        try (java.io.InputStream is = TransformerRegistry.class
                .getResourceAsStream("/data/transformers_g1/transformers.json")) {
            if (is != null) {
                com.google.gson.JsonArray array = com.google.gson.JsonParser.parseReader(
                        new java.io.InputStreamReader(is, java.nio.charset.StandardCharsets.UTF_8)).getAsJsonArray();
                for (com.google.gson.JsonElement element : array) {
                    com.google.gson.JsonObject object = element.getAsJsonObject();
                    map.put(object.get("name").getAsString(), object);
                }
            }
        } catch (Exception ignored) {
        }
        return map;
    }

    private static float dataFloat(String transformer, String key, float fallback) {
        com.google.gson.JsonObject object = TRANSFORMER_DATA.get(transformer);
        return object != null && object.has(key) ? object.get(key).getAsFloat() : fallback;
    }

    public static float playerWidth(String transformer, int form) {
        return dataFloat(transformer, form == 1 ? "vehicleWidth" : "robotWidth",
                fallbackWidth(transformer, form));
    }

    private static float fallbackWidth(String transformer, int form) {
        if (isMegatron(transformer)) {
            return form == 1 ? 2.8F : 2.5F;
        }
        if (isSoundwave(transformer)) {
            return form == 1 ? 0.55F : 2.2F;
        }
        if ("ratchet".equals(transformer)) {
            return form == 1 ? 5.5F : 0.875F;
        }
        return form == 1 ? 2.6F : 2.4F;
    }

    public static float playerHeight(String transformer, int form) {
        return dataFloat(transformer, form == 1 ? "vehicleHeight" : "robotHeight",
                fallbackHeight(transformer, form));
    }

    private static float fallbackHeight(String transformer, int form) {
        if (isMegatron(transformer)) {
            return form == 1 ? 2.2F : 9.0F;
        }
        if (isSoundwave(transformer)) {
            return form == 1 ? 0.42F : 7.5F;
        }
        if ("ratchet".equals(transformer)) {
            return form == 1 ? 3.0F : 6.1F;
        }
        return form == 1 ? 2.8F : 8.5F;
    }

    public static boolean isSoundwave(String transformer) {
        return "soundwave".equals(transformer);
    }

    public static double stepHeight(String transformer, int form) {
        return dataFloat(transformer, form == 1 ? "vehicleStepHeight" : "robotStepHeight",
                form == 1 ? 1.0F : 2.0F);
    }

    public static float jumpVelocity(String transformer) {
        return dataFloat(transformer, "jumpVelocity", 0.98F);
    }

    public static float fallTolerance(String transformer) {
        return dataFloat(transformer, "fallTolerance", 35.0F);
    }

    public static float speedMultiplier(String transformer, int form, boolean hasTrailer) {
        if (form != 1) {
            return 1.0F;
        }
        float base = dataFloat(transformer, "speedMultiplierVehicle", -1.0F);
        if (base < 0.0F) {
            base = isMegatron(transformer) ? 1.35F : (isSoundwave(transformer) ? 0.25F : 2.0F);
        }
        return hasTrailer ? base * 0.85F : base;
    }

    public static float meleeDamage(String transformer) {
        return isMegatron(transformer) ? 12.0F : 11.0F;
    }

    public static final net.minecraft.world.item.ArmorMaterial ENERGON_ARMOR_MATERIAL =
            new net.minecraft.world.item.ArmorMaterial(
                    Map.of(
                            ArmorItem.Type.BOOTS, 3,
                            ArmorItem.Type.LEGGINGS, 6,
                            ArmorItem.Type.CHESTPLATE, 8,
                            ArmorItem.Type.HELMET, 3),
                    18,
                    net.minecraft.sounds.SoundEvents.ARMOR_EQUIP_NETHERITE,
                    () -> net.minecraft.world.item.crafting.Ingredient.of(net.minecraft.world.item.Items.AMETHYST_SHARD),
                    List.of(new net.minecraft.world.item.ArmorMaterial.Layer(
                            net.minecraft.resources.ResourceLocation.fromNamespaceAndPath(TransformersG1Mod.MODID, "energon"))),
                    3.0F,
                    0.1F);

    public static final net.minecraft.core.Holder<net.minecraft.world.item.ArmorMaterial> ENERGON_ARMOR_MATERIAL_HOLDER =
            net.minecraft.core.Holder.direct(ENERGON_ARMOR_MATERIAL);

    public static final DeferredItem<RatchetArmorItem> RATCHET_HELMET =
            ITEMS.register("ratchet_helmet", () -> new RatchetArmorItem(ArmorItem.Type.HELMET, armorProps()));
    public static final DeferredItem<RatchetArmorItem> RATCHET_CHESTPLATE =
            ITEMS.register("ratchet_chestplate", () -> new RatchetArmorItem(ArmorItem.Type.CHESTPLATE, armorProps()));
    public static final DeferredItem<RatchetArmorItem> RATCHET_LEGGINGS =
            ITEMS.register("ratchet_leggings", () -> new RatchetArmorItem(ArmorItem.Type.LEGGINGS, armorProps()));
    public static final DeferredItem<RatchetArmorItem> RATCHET_BOOTS =
            ITEMS.register("ratchet_boots", () -> new RatchetArmorItem(ArmorItem.Type.BOOTS, armorProps()));

    public static final DeferredHolder<Block, EnergonCubeBlock> ENERGON_CUBE_BLOCK =
            BLOCKS.register("energon_cube", () -> new EnergonCubeBlock());

    public static final DeferredItem<EnergonCubeBlockItem> ENERGON_CUBE_ITEM =
            ITEMS.register("energon_cube", () -> new EnergonCubeBlockItem(ENERGON_CUBE_BLOCK.get(),
                    new Item.Properties().stacksTo(16).rarity(net.minecraft.world.item.Rarity.RARE)));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<EnergonCubeBlockEntity>> ENERGON_CUBE_ENTITY =
            BLOCK_ENTITIES.register("energon_cube", () -> BlockEntityType.Builder
                    .of(EnergonCubeBlockEntity::new, ENERGON_CUBE_BLOCK.get())
                    .build(null));

    public static final DeferredHolder<EntityType<?>, EntityType<SeatEntity>> SEAT_ENTITY =
            ENTITIES.register("seat", () -> EntityType.Builder
                    .<SeatEntity>of(SeatEntity::new, MobCategory.MISC)
                    .sized(0.1F, 0.1F)
                    .clientTrackingRange(10)
                    .updateInterval(3)
                    .build("seat"));

    public static final Map<String, DeferredItem<MorphItem>> MORPH_ITEMS = morphItems();

    private static Map<String, DeferredItem<MorphItem>> morphItems() {
        Map<String, DeferredItem<MorphItem>> map = new LinkedHashMap<>();
        for (String name : TRANSFORMERS.keySet()) {
            final String transformerName = name;
            map.put(name, ITEMS.register("morph_" + name,
                    () -> new MorphItem(new Item.Properties().stacksTo(1)
                            .rarity(net.minecraft.world.item.Rarity.EPIC), transformerName)));
        }
        return map;
    }

    public static final DeferredHolder<Block, SoundwavePlayerBlock> SOUNDWAVE_PLAYER_BLOCK =
            BLOCKS.register("soundwave_player", () -> new SoundwavePlayerBlock());

    public static final DeferredItem<BlockItem> SOUNDWAVE_PLAYER_ITEM =
            ITEMS.registerSimpleBlockItem("soundwave_player", SOUNDWAVE_PLAYER_BLOCK);

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<SoundwavePlayerBlockEntity>> SOUNDWAVE_PLAYER_ENTITY =
            BLOCK_ENTITIES.register("soundwave_player", () -> BlockEntityType.Builder
                    .of(SoundwavePlayerBlockEntity::new, SOUNDWAVE_PLAYER_BLOCK.get())
                    .build(null));

    private TransformerRegistry() {
    }

    public static TransformerData byIndex(int index) {
        List<TransformerData> all = List.copyOf(TRANSFORMERS.values());
        return all.get(Math.floorMod(index, all.size()));
    }

    public static int indexOf(String name) {
        int i = 0;
        for (String key : TRANSFORMERS.keySet()) {
            if (key.equals(name)) {
                return i;
            }
            i++;
        }
        return 0;
    }

    public static boolean isKnownTransformer(String name) {
        return TRANSFORMERS.containsKey(name);
    }

    private static TransformerData registerTransformer(TransformerData data) {
        TRANSFORMERS.put(data.name(), data);
        return data;
    }

    private static Item.Properties armorProps() {
        return new Item.Properties().rarity(net.minecraft.world.item.Rarity.EPIC);
    }

    private static DeferredHolder<SoundEvent, SoundEvent> registerSound(String name) {
        return SOUNDS.register(name,
                () -> SoundEvent.createVariableRangeEvent(rl(name)));
    }

    private static Map<String, Supplier<SoundEvent>> musicTracks() {
        Map<String, Supplier<SoundEvent>> map = new LinkedHashMap<>();
        map.put("soundwave_theme", () -> MUSIC_SOUNDWAVE_THEME.get());
        map.put("decepticon_march", () -> MUSIC_DECEPTICON_MARCH.get());
        map.put("autobot_harmony", () -> MUSIC_AUTOBOT_HARMONY.get());
        map.put("the_touch", () -> MUSIC_THE_TOUCH.get());
        map.put("g1_intro", () -> MUSIC_G1_INTRO.get());
        return map;
    }

    private static ResourceLocation rl(String path) {
        return ResourceLocation.fromNamespaceAndPath(TransformersG1Mod.MODID, path);
    }
}

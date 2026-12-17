package com.example.examplemod;

import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.UseAnim;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;

public class EnergonCubeBlockItem extends BlockItem
        implements software.bernie.geckolib.animatable.GeoItem {
    private final software.bernie.geckolib.animatable.instance.AnimatableInstanceCache cache =
            software.bernie.geckolib.util.GeckoLibUtil.createInstanceCache(this);

    public EnergonCubeBlockItem(Block block, Properties properties) {
        super(block, properties);
    }

    public static int getSips(ItemStack stack) {
        CompoundTag tag = stack.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY).copyTag();
        return Math.clamp(tag.getInt("Sips"), 0, EnergonCubeBlockEntity.MAX_SIPS);
    }

    public static ItemStack withSips(ItemStack stack, int sips) {
        CompoundTag tag = new CompoundTag();
        tag.putInt("Sips", Math.clamp(sips, 0, EnergonCubeBlockEntity.MAX_SIPS));
        stack.set(DataComponents.CUSTOM_DATA, CustomData.of(tag));
        return stack;
    }

    private static void setSips(ItemStack stack, int sips) {
        CompoundTag tag = stack.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY).copyTag();
        tag.putInt("Sips", Math.clamp(sips, 0, EnergonCubeBlockEntity.MAX_SIPS));
        stack.set(DataComponents.CUSTOM_DATA, CustomData.of(tag));
    }

    private static boolean canDrink(Player player) {
        return player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).ratchetEquipped()
                && player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).energon()
                < TransformerActionHandler.ENERGON_MAX - 0.01F;
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        int sips = getSips(stack);
        if (sips > 0 && !player.isShiftKeyDown() && canDrink(player)) {
            player.startUsingItem(hand);
            return InteractionResultHolder.consume(stack);
        }
        if (sips > 0 && !player.isShiftKeyDown() && !canDrink(player)) {
            if (!level.isClientSide) {
                player.displayClientMessage(
                        Component.translatable("message.transformers_g1.energon_humans_only"), true);
            }
            return InteractionResultHolder.fail(stack);
        }
        return super.use(level, player, hand);
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        if (entity instanceof Player player && !level.isClientSide && canDrink(player)) {
            float energon = player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).energon();
            float restored = Math.min(5.0F, TransformerActionHandler.ENERGON_MAX - energon);
            TransformerActionHandler.addEnergon(player, restored);
            level.playSound(null, player.blockPosition(), SoundEvents.GENERIC_DRINK,
                    SoundSource.PLAYERS, 0.8F, 1.1F);
            int sips = getSips(stack);
            setSips(stack, sips - 1);
            player.displayClientMessage(
                    Component.translatable("message.transformers_g1.energon_restored", restored), true);
        }
        return stack;
    }

    @Override
    public int getUseDuration(ItemStack stack, LivingEntity entity) {
        return getSips(stack) > 0 ? 24 : 0;
    }

    @Override
    public UseAnim getUseAnimation(ItemStack stack) {
        return UseAnim.DRINK;
    }

    @Override
    public boolean isBarVisible(ItemStack stack) {
        return getSips(stack) > 0;
    }

    @Override
    public int getBarWidth(ItemStack stack) {
        return getSips(stack) * 20 / EnergonCubeBlockEntity.MAX_SIPS;
    }

    @Override
    public int getBarColor(ItemStack stack) {
        return 0xFFE85CD6;
    }

    @Override
    public void appendHoverText(ItemStack stack, net.minecraft.world.item.Item.TooltipContext context,
                                java.util.List<Component> tooltip, net.minecraft.world.item.TooltipFlag flag) {
        int sips = getSips(stack);
        if (sips > 0) {
            tooltip.add(Component.translatable("tooltip.transformers_g1.energon_cube_charged", sips,
                    EnergonCubeBlockEntity.MAX_SIPS));
        } else {
            tooltip.add(Component.translatable("tooltip.transformers_g1.energon_cube_empty"));
        }
        super.appendHoverText(stack, context, tooltip, flag);
    }

    @Override
    public void registerControllers(software.bernie.geckolib.animation.AnimatableManager.ControllerRegistrar controllers) {
    }

    @Override
    public software.bernie.geckolib.animatable.instance.AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.cache;
    }
}

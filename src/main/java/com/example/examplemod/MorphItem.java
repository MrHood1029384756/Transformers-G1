package com.example.examplemod;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.network.PacketDistributor;

public class MorphItem extends Item {
    private final String transformer;

    public MorphItem(Properties properties, String transformer) {
        super(properties);
        this.transformer = transformer;
    }

    public String transformer() {
        return this.transformer;
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!level.isClientSide && TransformerRegistry.isKnownTransformer(this.transformer)) {
            ModAttachmentsAndNetwork.TransformerState state =
                    player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
            player.setData(ModAttachmentsAndNetwork.TRANSFORMER_STATE,
                    state.withTransformer(TransformerRegistry.indexOf(this.transformer)));
            TransformerActionHandler.clearRatchet(player);
            TransformerActionHandler.equipRatchet(player, true);
            TransformerActionHandler.syncEnergon(player);
            if (player instanceof ServerPlayer serverPlayer) {
                PacketDistributor.sendToPlayer(serverPlayer,
                        new ModAttachmentsAndNetwork.SyncTransformerPayload(
                                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).energon(),
                                0,
                                player.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE).combatStance().ordinal(),
                                false, 0));
            }
            player.displayClientMessage(Component.translatable(
                    "command.transformers_g1.ratchet_set", player.getName().getString()), true);
            player.level().playSound(null, player.blockPosition(),
                    TransformerRegistry.RATCHET_TRANSFORM_SOUND.get(),
                    net.minecraft.sounds.SoundSource.PLAYERS, 1.0F, 1.0F);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }
}

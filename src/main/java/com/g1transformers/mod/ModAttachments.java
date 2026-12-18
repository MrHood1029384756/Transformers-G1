package com.g1transformers.mod;

import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

public final class ModAttachments {
    public static final DeferredRegister<AttachmentType<?>> ATTACHMENTS =
            DeferredRegister.create(NeoForgeRegistries.Keys.ATTACHMENT_TYPES, G1TransformersMod.MODID);

    public static final DeferredHolder<AttachmentType<?>, AttachmentType<TransformerData>> DATA =
            ATTACHMENTS.register("data", () -> AttachmentType
                    .builder(() -> TransformerData.DEFAULT)
                    .serialize(TransformerData.CODEC)
                    .copyOnDeath()
                    .build());

    private ModAttachments() {
    }
}

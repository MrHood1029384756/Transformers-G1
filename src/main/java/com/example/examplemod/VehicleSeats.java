package com.example.examplemod;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;

import java.util.ArrayList;
import java.util.List;

public final class VehicleSeats {
    private VehicleSeats() {
    }

    public record SeatSpot(int type, double side, double up, double forward) {
    }

    public static List<SeatSpot> spotsFor(String transformer) {
        return switch (transformer) {
            case "ratchet" -> List.of(
                    new SeatSpot(0, -0.7D, 0.7D, 1.6D),
                    new SeatSpot(0, 0.7D, 0.7D, 1.6D),
                    new SeatSpot(0, -0.7D, 0.7D, 0.0D),
                    new SeatSpot(0, 0.7D, 0.7D, 0.0D),
                    new SeatSpot(0, -0.7D, 0.7D, -1.6D),
                    new SeatSpot(0, 0.7D, 0.7D, -1.6D));
            case "optimus_prime" -> List.of(
                    new SeatSpot(0, -0.45D, 1.1D, 0.9D),
                    new SeatSpot(0, 0.45D, 1.1D, 0.9D));
            case "soundwave" -> List.of(
                    new SeatSpot(0, -0.7D, 0.7D, 1.4D),
                    new SeatSpot(0, 0.7D, 0.7D, 1.4D),
                    new SeatSpot(0, -0.7D, 0.7D, -1.4D),
                    new SeatSpot(0, 0.7D, 0.7D, -1.4D));
            case "megatron" -> List.of(
                    new SeatSpot(0, -0.5D, 1.0D, 1.0D),
                    new SeatSpot(0, 0.5D, 1.0D, 1.0D));
            default -> List.of();
        };
    }

    public static List<SeatEntity> ownedSeats(Player vehicle, int type) {
        List<SeatEntity> seats = vehicle.level().getEntitiesOfClass(SeatEntity.class,
                vehicle.getBoundingBox().inflate(24.0D),
                s -> vehicle.getUUID().equals(s.getOwnerUUID()));
        if (type < 0) {
            return seats;
        }
        List<SeatEntity> filtered = new ArrayList<>();
        for (SeatEntity seat : seats) {
            if (matchesType(seat, type)) {
                filtered.add(seat);
            }
        }
        return filtered;
    }

    private static boolean matchesType(SeatEntity seat, int type) {
        if (type == 1) {
            return seat.offsetZ() < -3.0D;
        }
        return seat.offsetZ() >= -3.0D;
    }

    public static void spawnVehicleSeats(Player vehicle) {
        if (vehicle.level().isClientSide) {
            return;
        }
        ModAttachmentsAndNetwork.TransformerState state =
                vehicle.getData(ModAttachmentsAndNetwork.TRANSFORMER_STATE);
        String transformer = TransformerRegistry.byIndex(state.transformerIndex()).name();
        for (SeatSpot spot : spotsFor(transformer)) {
            SeatEntity seat = new SeatEntity(vehicle.level(), vehicle, spot.side(), spot.up(), spot.forward());
            vehicle.level().addFreshEntity(seat);
        }
    }

    public static void removeVehicleSeats(Player vehicle) {
        for (SeatEntity seat : ownedSeats(vehicle, 0)) {
            seat.discard();
        }
    }

    public static void spawnTrailerSeats(Player vehicle) {
        if (vehicle.level().isClientSide) {
            return;
        }
        for (SeatSpot spot : List.of(
                new SeatSpot(1, -0.9D, 1.3D, -6.4D),
                new SeatSpot(1, 0.9D, 1.3D, -6.4D))) {
            SeatEntity seat = new SeatEntity(vehicle.level(), vehicle, spot.side(), spot.up(), spot.forward());
            vehicle.level().addFreshEntity(seat);
        }
    }

    public static void removeTrailerSeats(Player vehicle) {
        for (SeatEntity seat : ownedSeats(vehicle, 1)) {
            seat.discard();
        }
    }

    public static void handleBoarding(Player clicker, Player vehicle) {
        if (clicker.level().isClientSide || clicker == vehicle || clicker.isPassenger()) {
            return;
        }
        for (SeatEntity seat : ownedSeats(vehicle, -1)) {
            if (seat.getPassengers().isEmpty() && seat.isAlive()) {
                boolean mounted = clicker.startRiding(seat, true);
                if (mounted) {
                    clicker.displayClientMessage(
                            Component.translatable("message.transformers_g1.seat_mounted"), true);
                    clicker.level().playSound(null, seat.blockPosition(),
                            net.minecraft.sounds.SoundEvents.METAL_PRESSURE_PLATE_CLICK_ON,
                            net.minecraft.sounds.SoundSource.PLAYERS, 0.6F, 1.2F);
                }
                return;
            }
        }
        clicker.displayClientMessage(
                Component.translatable("message.transformers_g1.seats_full"), true);
    }
}

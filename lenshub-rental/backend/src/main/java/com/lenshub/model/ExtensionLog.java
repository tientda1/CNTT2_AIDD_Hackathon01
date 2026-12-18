package com.lenshub.model;
import jakarta.persistence.*;
import java.time.LocalDate;
@Entity
@Table(name="extension_logs")
public class ExtensionLog {
 @Id @GeneratedValue(strategy=GenerationType.IDENTITY)
 private Long id;
 @Column(name="rental_id", nullable=false)
 private Long rentalId;
 @Column(name="old_end_date", nullable=false)
 private LocalDate oldEndDate;
 @Column(name="new_end_date", nullable=false)
 private LocalDate newEndDate;
 @Column(name="added_days", nullable=false)
 private int addedDays;
 @Column(name="fee", nullable=false)
 private int fee;
 @Column(name="created_at", nullable=false)
 private LocalDate createdAt;
 protected ExtensionLog() {}
 public ExtensionLog(Long rentalId, LocalDate oldEndDate, LocalDate newEndDate, int addedDays, int fee, LocalDate createdAt) {
 this.rentalId = rentalId;
 this.oldEndDate = oldEndDate;
 this.newEndDate = newEndDate;
 this.addedDays = addedDays;
 this.fee = fee;
 this.createdAt = createdAt;
 }
 public Long getId() { return id; }
 public Long getRentalId() { return rentalId; }
 public LocalDate getOldEndDate() { return oldEndDate; }
 public LocalDate getNewEndDate() { return newEndDate; }
 public int getAddedDays() { return addedDays; }
 public int getFee() { return fee; }
 public LocalDate getCreatedAt() { return createdAt; }
}

package com.lenshub.repository;

import com.lenshub.model.Rental;
import com.lenshub.model.RentalStatus;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import java.util.Optional;

public interface RentalRepository extends JpaRepository<Rental, Long> {
  @Query("select r.device.id from Rental r where r.id = :id")
  Optional<Long> findDeviceId(@Param("id") Long id);
  List<Rental> findAllByOrderByIdAsc();

  List<Rental> findByDeviceIdAndStatusIn(Long deviceId, List<RentalStatus> statuses);
}

package com.lenshub.repository;

import com.lenshub.model.Device;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import jakarta.persistence.LockModeType;
import java.util.Optional;

public interface DeviceRepository extends JpaRepository<Device, Long> {
  @Lock(LockModeType.PESSIMISTIC_WRITE)
  @Query("select d from Device d where d.id = :id")
  Optional<Device> findForUpdate(@Param("id") Long id);
  List<Device> findAllByOrderByIdAsc();
}

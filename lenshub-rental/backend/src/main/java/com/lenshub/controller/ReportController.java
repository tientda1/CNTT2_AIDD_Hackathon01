package com.lenshub.controller;
import com.lenshub.service.RentalService;
import java.util.Map;
import org.springframework.web.bind.annotation.*;
@RestController
@RequestMapping("/api/reports")
public class ReportController {
  private final RentalService service;
  public ReportController(RentalService service) { this.service = service; }
  @GetMapping("/returns")
  public Map<String, Object> returns(@RequestParam(required=false) String from, @RequestParam(required=false) String to) {
    return service.returnReport(from, to);
  }
}

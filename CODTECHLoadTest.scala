/**
 * CODTECH Internship - Task 4
 * Load Testing with Gatling
 * Author: [Ankit Paul]
 *
 * Description: Advanced load testing simulation for a web application.
 *              Tests system performance under:
 *              - Ramp-up load
 *              - Steady-state load
 *              - Spike load
 *              - Soak (endurance) load
 *
 * Target: https://the-internet.herokuapp.com  (public demo app)
 * Tool:   Gatling 3.x (https://gatling.io)
 *
 * Run: ./gatling.sh  (Linux/Mac)  |  gatling.bat  (Windows)
 *      Place this file in: gatling/user-files/simulations/
 */

package codtech

import io.gatling.core.Predef._
import io.gatling.http.Predef._
import scala.concurrent.duration._

class CODTECHLoadTest extends Simulation {

  // ─────────────────────────────────────────────
  //  HTTP Configuration
  // ─────────────────────────────────────────────
  val httpProtocol = http
    .baseUrl("https://the-internet.herokuapp.com")
    .acceptHeader("text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8")
    .acceptLanguageHeader("en-US,en;q=0.5")
    .acceptEncodingHeader("gzip, deflate")
    .userAgentHeader("Gatling/CODTECH-LoadTest-3.x")
    .connectionHeader("keep-alive")
    .disableFollowRedirect          // handle redirects manually for precise measurement


  // ─────────────────────────────────────────────
  //  Test Data (CSV feed for varied user input)
  // ─────────────────────────────────────────────
  // users.csv content:
  // username,password
  // tomsmith,SuperSecretPassword!
  // tomsmith,SuperSecretPassword!
  val feeder = csv("users.csv").circular


  // ─────────────────────────────────────────────
  //  Scenarios
  // ─────────────────────────────────────────────

  /** Scenario 1 – Browse (anonymous user visiting pages) */
  val browseScenario = scenario("Browse – Anonymous User")
    .exec(
      http("GET Homepage")
        .get("/")
        .check(status.is(200))
        .check(responseTimeInMillis.lte(3000))
    )
    .pause(1, 2)

    .exec(
      http("GET Checkboxes Page")
        .get("/checkboxes")
        .check(status.is(200))
        .check(bodyString.contains("checkbox"))
    )
    .pause(1, 3)

    .exec(
      http("GET Dropdown Page")
        .get("/dropdown")
        .check(status.is(200))
    )
    .pause(1, 2)

    .exec(
      http("GET Dynamic Loading Page")
        .get("/dynamic_loading/1")
        .check(status.is(200))
    )
    .pause(2, 4)

    .exec(
      http("GET Tables Page")
        .get("/tables")
        .check(status.is(200))
    )


  /** Scenario 2 – Login Flow */
  val loginScenario = scenario("Login – Authenticated User")
    .feed(feeder)

    .exec(
      http("GET Login Page")
        .get("/login")
        .check(status.is(200))
        .check(bodyString.contains("username"))
    )
    .pause(1, 2)

    .exec(
      http("POST Login – Submit Credentials")
        .post("/authenticate")
        .formParam("username", "#{username}")
        .formParam("password", "#{password}")
        .check(status.in(200, 302))
    )
    .pause(1, 3)

    .exec(
      http("GET Secure Area")
        .get("/secure")
        .check(status.in(200, 302))
    )
    .pause(1, 2)

    .exec(
      http("GET Logout")
        .get("/logout")
        .check(status.in(200, 302))
    )


  /** Scenario 3 – Heavy API-like Navigation */
  val heavyScenario = scenario("Heavy Navigation")
    .repeat(5) {
      exec(
        http("GET Random Page")
          .get("/")
          .check(status.is(200))
      )
      .pause(500.milliseconds, 1.second)
    }
    .exec(
      http("GET Slow Ajax")
        .get("/slow")
        .check(status.in(200, 404))    // page may not exist; we measure response
    )


  // ─────────────────────────────────────────────
  //  Performance Thresholds (Assertions)
  // ─────────────────────────────────────────────
  val assertions = Seq(
    // Global: 99th-percentile response time < 5 seconds
    global.responseTime.percentile(99).lte(5000),
    // Global: 95th-percentile response time < 3 seconds
    global.responseTime.percentile(95).lte(3000),
    // Global: mean response time < 1.5 seconds
    global.responseTime.mean.lte(1500),
    // Global: success rate >= 95%
    global.successfulRequests.percent.gte(95),
    // Browse scenario: max response time < 4 seconds
    details("GET Homepage").responseTime.max.lte(4000),
    // Login scenario: success rate >= 90%
    details("POST Login – Submit Credentials").successfulRequests.percent.gte(90),
  )


  // ─────────────────────────────────────────────
  //  Load Profiles
  // ─────────────────────────────────────────────

  /**
   * Profile 1 – RAMP-UP TEST
   * Gradually increase from 1 to 50 users over 2 minutes.
   * Purpose: Find the breaking point / degradation threshold.
   */
  val rampUpSetup = setUp(
    browseScenario.inject(
      rampUsers(50).during(2.minutes)
    ),
    loginScenario.inject(
      rampUsers(20).during(2.minutes)
    )
  )
  .protocols(httpProtocol)
  .assertions(assertions: _*)


  /**
   * Profile 2 – STEADY STATE TEST
   * Maintain constant load of 30 users for 5 minutes.
   * Purpose: Assess stability under sustained normal traffic.
   */
  val steadyStateSetup = setUp(
    browseScenario.inject(
      nothingFor(10.seconds),              // warm-up pause
      atOnceUsers(5),                      // immediate baseline
      rampUsers(25).during(1.minute),      // ramp to target
      constantUsersPerSec(30).during(5.minutes)  // sustain
    )
  )
  .protocols(httpProtocol)
  .assertions(assertions: _*)


  /**
   * Profile 3 – SPIKE TEST
   * Sudden burst to 200 users, then drop back.
   * Purpose: Assess recovery from traffic spikes.
   */
  val spikeSetup = setUp(
    browseScenario.inject(
      constantUsersPerSec(10).during(1.minute),   // normal load
      atOnceUsers(190),                            // SPIKE!
      nothingFor(30.seconds),                      // hold
      rampUsers(10).during(1.minute)               // recover
    )
  )
  .protocols(httpProtocol)
  .assertions(
    global.responseTime.percentile(99).lte(8000),   // relaxed threshold for spike
    global.successfulRequests.percent.gte(85)
  )


  /**
   * Profile 4 – SOAK (ENDURANCE) TEST
   * Moderate load for 10 minutes.
   * Purpose: Detect memory leaks, resource exhaustion over time.
   */
  val soakSetup = setUp(
    browseScenario.inject(
      rampUsers(20).during(2.minutes),
      constantUsersPerSec(20).during(8.minutes)
    ),
    loginScenario.inject(
      nothingFor(30.seconds),
      rampUsers(10).during(2.minutes),
      constantUsersPerSec(10).during(8.minutes)
    )
  )
  .protocols(httpProtocol)
  .assertions(assertions: _*)


  // ─────────────────────────────────────────────
  //  Active Profile Selection
  //  Comment/uncomment the setup you want to run.
  // ─────────────────────────────────────────────
  setUp(
    browseScenario.inject(
      nothingFor(5.seconds),
      atOnceUsers(5),
      rampUsers(20).during(1.minute),
      constantUsersPerSec(30).during(3.minutes),
      rampUsersPerSec(30).to(1).during(30.seconds)   // cool-down
    ),
    loginScenario.inject(
      nothingFor(15.seconds),
      rampUsers(10).during(1.minute),
      constantUsersPerSec(10).during(3.minutes)
    ),
    heavyScenario.inject(
      nothingFor(30.seconds),
      rampUsers(5).during(1.minute)
    )
  )
  .protocols(httpProtocol)
  .assertions(assertions: _*)
}

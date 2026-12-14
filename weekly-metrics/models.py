from dataclasses import dataclass

@dataclass
class WeeklyStats:
    campaign_id: str
    campaign_name: str
    impressions: int = 0
    clicks: int = 0
    cost_yen: float = 0.0
    conversions: float = 0.0

    @property
    def ctr_pct(self) -> float:
        return self.clicks / self.impressions * 100 if self.impressions else 0.0

    @property
    def cvr_pct(self) -> float:
        return self.conversions / self.clicks * 100 if self.clicks else 0.0

    @property
    def avg_cpc_yen(self) -> float:
        return self.cost_yen / self.clicks if self.clicks else 0.0

    @property
    def cpa_yen(self) -> float:
        return self.cost_yen / self.conversions if self.conversions else 0.0
